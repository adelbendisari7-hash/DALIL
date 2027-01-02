"""Génère les carnets Kaggle de l'étape 7 (format .ipynb) à partir des cellules ci-dessous.

    python ml/kaggle/make_notebooks.py

Les carnets supposent un jeu de données Kaggle privé « dalil-pipeline » contenant le dépôt
(backend/, data/pipeline/, data/seed/, data/test/, data/processed/) ; voir ml/kaggle/README.md.
"""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

HERE = Path(__file__).parent

SETUP = '''import glob, json, os, random, shutil, time
from collections import Counter
# Le jeu de données « dalil-pipeline » est monté sous /kaggle/input (chemin variable selon Kaggle) :
# on cherche le dossier qui contient backend/ et data/.
INPUT = next(root for root, dirs, _ in os.walk("/kaggle/input") if "backend" in dirs and "data" in dirs)
REPO = "/kaggle/working/dalil"
if not os.path.exists(REPO):
    shutil.copytree(INPUT, REPO)
os.chdir(REPO)
print(sorted(os.listdir(REPO)))'''

NB_TRANSLATE = [
    ("md", "# DALIL : traduction des corpus (étape 6)\n\nParamètres Kaggle : **GPU T4**, **Internet activé**. "
           "Le cache de traduction est écrit au fil de l'eau : si la session s'arrête, relancer la dernière cellule reprend "
           "là où elle s'était arrêtée. À la fin, télécharger `data/processed/` depuis l'onglet *Output*."),
    ("code", SETUP),
    ("code", "!pip install -q sentencepiece sacremoses py7zr pydantic-settings"),
    ("code", "!python data/pipeline/run.py translate --sources nhtsa_complaints,nhtsa_recalls,stackexchange_mechanics,cvffad --redo-uppercase --review 200"),
    ("code", "!python data/pipeline/run.py report && cat data/processed/report.md\n"
             "!cd data && zip -qr /kaggle/working/dalil_processed.zip processed -x 'processed/llm/*'\n"
             "!du -sh /kaggle/working/dalil_processed.zip"),
]

NB_ENCODER = [
    ("md", "# DALIL : classifieur de famille de pièce par encodeur multilingue affiné (variante B)\n\n"
           "Paramètres Kaggle : **GPU T4**, **Internet activé**. Sortie : dossier ONNX à copier dans `ml/artifacts/` "
           "puis à évaluer avec `python ml/evaluate.py --model B=ml/artifacts/<dossier>`.\n\n"
           "Configurations (section 6.3) : `fr` (textes traduits en français), `en+fr` "
           "(textes anglais d'origine + français : transfert multilingue sans traduction) et `set` : le jeu commun "
           "`data/processed/train_set/` (`python ml/build_training_set.py`), le même que la variante A, avec un poids "
           "par exemple selon la confiance de l'étiquette (L'Argus, NHTSA…)."),
    ("code", SETUP),
    ("code", '!pip install -q -U "transformers>=4.48" accelerate onnx onnxruntime onnxscript'),
    ("code", '''MODEL_ID = "__MODEL__"   # à comparer : "jhu-clsp/mmBERT-base", "almanach/camembert-base", "almanach/camembertav2-base"
CONFIG = "__CONFIG__"    # "set" (jeu commun pondéré), "fr" (textes traduits) ou "en+fr" (transfert depuis l'anglais)
MAX_LEN, EPOCHS, LR, BATCH, SEED, MIN_PER_CLASS = 256, __EPOCHS__, __LR__, 32, 13, 5
SET_DIR, TARGET = "__SET__", "__TARGET__"   # jeu commun et cible (« part » ou « family »)
NAME = f"{MODEL_ID.split('/')[-1]}_{CONFIG.replace('+', '-')}"
OUT = f"/kaggle/working/{NAME}"
os.makedirs(OUT, exist_ok=True)'''),
    ("code", '''def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

faults = json.load(open("data/seed/faults.json", encoding="utf-8"))["faults"]
f2p = {f["slug"]: max(f["parts"].items(), key=lambda x: x[1])[0] for f in faults}
examples = [{"text": r["text"], "label": f2p[r["fault"]], "src": "seed", "weight": 1.0}
            for r in load_jsonl("data/seed/diagnosis_examples_fr.jsonl")]
for p in ([] if CONFIG == "set" else sorted(glob.glob("data/processed/train/*.jsonl"))):
    for r in load_jsonl(p):
        label = r.get("category") or r.get("family")
        if not label:
            continue
        if CONFIG == "fr":
            text = r["text"] if r["lang"] == "fr" else r.get("text_fr")
        else:
            text = r["text"] if r["lang"] in ("en", "fr") else r.get("text_fr")
        if text:
            examples.append({"text": text[:2000], "label": label, "src": r["source"], "weight": 1.0})
if CONFIG == "set":   # même découpage et mêmes poids que la variante A (train_baseline.py --set)
    print(json.load(open(f"{SET_DIR}/stats.json", encoding="utf-8")))
    train = [{**r, "src": r["source"]} for r in load_jsonl(f"{SET_DIR}/train.jsonl")]
    val = [{**r, "src": r["source"]} for r in load_jsonl(f"{SET_DIR}/val.jsonl")]
    counts = Counter(e["label"] for e in train)
    train = [e for e in train if counts[e["label"]] >= MIN_PER_CLASS]
    labels = sorted({e["label"] for e in train})
    val = [e for e in val if e["label"] in labels]
    examples = train + val
else:
    counts = Counter(e["label"] for e in examples)
    examples = [e for e in examples if counts[e["label"]] >= MIN_PER_CLASS]
    labels = sorted({e["label"] for e in examples})
    random.Random(SEED).shuffle(examples)
    n_val = max(50, len(examples) // 10)
    val, train = examples[:n_val], examples[n_val:]
lid = {l: i for i, l in enumerate(labels)}
dev = [d for d in load_jsonl("data/test/dev_fr_synthetique.jsonl") if d.get("text") and d.get("expect")]
if TARGET == "family":   # attendus du jeu dev = pièces -> familles
    _cats = json.load(open("data/seed/part_categories.json", encoding="utf-8"))["families"]
    _p2f = {c["slug"]: f["slug"] for f in _cats for c in f.get("children", [])} | {f["slug"]: f["slug"] for f in _cats}
    dev = [{**d, "expect": sorted({_p2f.get(x, x) for x in d["expect"]})} for d in dev]
print(f"{len(train)} entraînement, {len(val)} validation, {len(dev)} dev FR, {len(labels)} classes")
print(Counter(e["src"] for e in examples))'''),
    ("code", '''import torch
from torch.utils.data import DataLoader
from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup

torch.manual_seed(SEED)
tok = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_ID, num_labels=len(labels), id2label=dict(enumerate(labels)), label2id=lid).to("cuda")

def collate(batch):
    enc = tok([b["text"] for b in batch], truncation=True, max_length=MAX_LEN, padding=True, return_tensors="pt")
    enc["labels"] = torch.tensor([lid[b["label"]] for b in batch])
    enc["weights"] = torch.tensor([float(b.get("weight", 1.0)) for b in batch])
    return enc

@torch.no_grad()
def predict(texts, bs=64):
    model.eval()
    out = []
    for i in range(0, len(texts), bs):
        enc = tok(texts[i:i + bs], truncation=True, max_length=MAX_LEN, padding=True, return_tensors="pt").to("cuda")
        with torch.autocast("cuda", dtype=torch.float16):
            out.append(model(**enc).logits.float().softmax(-1).cpu())
    model.train()
    return torch.cat(out)

def topk(probs, gold_sets, k):
    idx = probs.topk(k, dim=-1).indices.tolist()
    return round(sum(any(labels[j] in g for j in row) for row, g in zip(idx, gold_sets)) / len(gold_sets), 3)

def evaluate():
    pv = predict([e["text"] for e in val])
    pd = predict([d["text"] for d in dev])
    gv, gd = [{e["label"]} for e in val], [set(d["expect"]) for d in dev]
    return {"val_top1": topk(pv, gv, 1), "val_top3": topk(pv, gv, 3), "dev_top1": topk(pd, gd, 1), "dev_top3": topk(pd, gd, 3)}

dl = DataLoader(train, batch_size=BATCH, shuffle=True, collate_fn=collate)
opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=0.01)
sched = get_linear_schedule_with_warmup(opt, int(0.06 * len(dl) * EPOCHS), len(dl) * EPOCHS)
scaler = torch.amp.GradScaler("cuda")
ckpt, start, history = f"{OUT}/checkpoint.pt", 0, []
if os.path.exists(ckpt):   # reprise après une session Kaggle interrompue (sauvegarde à chaque époque)
    state = torch.load(ckpt, weights_only=False)
    model.load_state_dict(state["model"]); opt.load_state_dict(state["opt"]); sched.load_state_dict(state["sched"])
    start, history = state["epoch"] + 1, state["history"]
for epoch in range(start, EPOCHS):
    t0 = time.time()
    for step, batch in enumerate(dl):
        batch = {k: v.to("cuda") for k, v in batch.items()}
        y, w = batch.pop("labels"), batch.pop("weights")
        with torch.autocast("cuda", dtype=torch.float16):
            logits = model(**batch).logits
        # perte pondérée : une étiquette tirée des réponses du forum compte moins qu'une solution confirmée
        loss = (torch.nn.functional.cross_entropy(logits.float(), y, reduction="none") * w).sum() / w.sum()
        scaler.scale(loss).backward()
        scaler.unscale_(opt)
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        scaler.step(opt); scaler.update(); opt.zero_grad(); sched.step()
        if step % 100 == 0:
            print(f"époque {epoch} pas {step}/{len(dl)} perte {loss.item():.3f}")
    history.append({"epoch": epoch, **evaluate(), "minutes": round((time.time() - t0) / 60, 1)})
    print(history[-1])
    torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(),
                "epoch": epoch, "history": history}, ckpt)'''),
    ("code", '''# Export ONNX : le portable l'exécute avec onnxruntime, sans PyTorch
model.save_pretrained(f"{OUT}/hf"); tok.save_pretrained(f"{OUT}/hf")
export = AutoModelForSequenceClassification.from_pretrained(f"{OUT}/hf", attn_implementation="eager").eval()

class Logits(torch.nn.Module):
    def __init__(self, m):
        super().__init__(); self.m = m
    def forward(self, input_ids, attention_mask):
        return self.m(input_ids=input_ids, attention_mask=attention_mask).logits

onnx_dir = f"{OUT}/onnx"
os.makedirs(onnx_dir, exist_ok=True)
sample = tok(["le volant tremble quand je freine"], return_tensors="pt")
torch.onnx.export(Logits(export), (sample["input_ids"], sample["attention_mask"]), f"{onnx_dir}/model.onnx",
                  input_names=["input_ids", "attention_mask"], output_names=["logits"],
                  dynamic_axes={"input_ids": {0: "b", 1: "t"}, "attention_mask": {0: "b", 1: "t"}, "logits": {0: "b"}},
                  opset_version=17, dynamo=False)   # exportateur classique : axes dynamiques fiables
tok.save_pretrained(onnx_dir)   # écrit tokenizer.json
json.dump({"target": TARGET, "labels": labels, "version": f"{NAME}-{time.strftime('%Y%m%d')}", "max_length": MAX_LEN,
           "history": history, "model_id": MODEL_ID, "config": CONFIG},
          open(f"{onnx_dir}/labels.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# Vérification : mêmes sorties en ONNX et en PyTorch
import numpy as np, onnxruntime as ort
sess = ort.InferenceSession(f"{onnx_dir}/model.onnx", providers=["CPUExecutionProvider"])
o = sess.run(None, {"input_ids": sample["input_ids"].numpy(), "attention_mask": sample["attention_mask"].numpy()})[0]
with torch.no_grad():
    t = export(**sample).logits.numpy()
print("écart max ONNX / PyTorch :", float(np.abs(o - t).max()))

# Quantification int8 : modèle ~4 fois plus léger et plus rapide sur le processeur du portable.
# On ne la garde que si la précision sur le jeu dev ne baisse pas de plus d'un point.
from onnxruntime.quantization import QuantType, quantize_dynamic
quantize_dynamic(f"{onnx_dir}/model.onnx", f"{OUT}/model.int8.onnx", weight_type=QuantType.QInt8)

def ort_dev_scores(path):
    sess = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
    rows = []
    for d in dev:
        enc = tok([d["text"]], truncation=True, max_length=MAX_LEN, return_tensors="np")
        logits = sess.run(None, {"input_ids": enc["input_ids"].astype(np.int64), "attention_mask": enc["attention_mask"].astype(np.int64)})[0][0]
        rows.append(torch.tensor(logits).softmax(-1))
    probs = torch.stack(rows)
    gd = [set(d["expect"]) for d in dev]
    return {"dev_top1": topk(probs, gd, 1), "dev_top3": topk(probs, gd, 3)}

fp32, int8 = ort_dev_scores(f"{onnx_dir}/model.onnx"), ort_dev_scores(f"{OUT}/model.int8.onnx")
print("fp32", fp32, "int8", int8)
meta = json.load(open(f"{onnx_dir}/labels.json", encoding="utf-8"))
meta.update({"onnx_fp32": fp32, "onnx_int8": int8})
if int8["dev_top1"] >= fp32["dev_top1"] - 0.01:
    shutil.move(f"{OUT}/model.int8.onnx", f"{onnx_dir}/model.onnx")
    meta["quantization"] = "int8 dynamique"
json.dump(meta, open(f"{onnx_dir}/labels.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("taille du modèle :", round(os.path.getsize(f"{onnx_dir}/model.onnx") / 1e6), "Mo", meta.get("quantization", "fp32"))
shutil.make_archive(f"/kaggle/working/{NAME}_onnx", "zip", onnx_dir)
print(history)'''),
]

# --- Cellules communes aux carnets 03 (entraînement) et 04 (reprise d'un adaptateur déjà entraîné) ---

# torchao 0.10 préinstallé sur Kaggle : peft refuse alors de charger un adaptateur (ImportError).
PIP_LLM = '!pip install -q -U "transformers>=4.51" peft trl bitsandbytes accelerate datasets\n!pip uninstall -y -q torchao'

EVAL_CELL = r'''# Évaluation sur la validation : JSON valide, panne correcte en tête, aucune panne hors des candidats
import re
def generate(messages, max_new_tokens=512):
    prompt = tok.apply_chat_template(messages[:2], tokenize=False, add_generation_prompt=True)
    ids = tok(prompt, return_tensors="pt").to(model.device)
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=max_new_tokens, do_sample=False, use_cache=True)
    return tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)

ok_json = ok_top1 = ok_cands = 0
samples = []
t_eval = time.time()
val = data["val"].select(range(min(N_EVAL, len(data["val"]))))
for i, ex in enumerate(val):
    gold = json.loads(ex["messages"][2]["content"])["ranking"][0]["fault"]
    cands = {c["slug"] for c in json.loads(ex["messages"][1]["content"])["candidats"]}
    text = generate(ex["messages"])
    if i < 3:
        print(f"--- réponse {i} (attendu : {gold}) ---\n{text[:800]}", flush=True)
    m = re.search(r"\{.*\}", text, re.S)
    try:
        ranking = json.loads(m.group(0))["ranking"]
        ok_json += 1
        ok_top1 += ranking[0]["fault"] == gold
        ok_cands += all(r["fault"] in cands for r in ranking)
    except Exception:
        pass
    samples.append({"gold": gold, "output": text})
    if time.time() - t_eval > MAX_EVAL_MIN * 60:
        print(f"Budget d'évaluation atteint après {i + 1} exemples", flush=True)
        val = val.select(range(i + 1))
        break
    if i % 10 == 0:
        print(f"évaluation {i}/{len(val)} ({time.time() - t_eval:.0f} s)", flush=True)
n = len(val)
result = {"n": n, "json_valide": ok_json, "top1": ok_top1, "candidats_respectes": ok_cands}
print(f"JSON valide {ok_json}/{n}, panne correcte en tête {ok_top1}/{n}, candidats respectés {ok_cands}/{n}")
with open(f"/kaggle/working/{NAME}-evaluation.json", "w", encoding="utf-8") as fh:
    json.dump({"resultat": result, "reponses": samples}, fh, ensure_ascii=False, indent=1)'''

MERGE_CELL = '''# Fusion de l'adaptateur dans le modèle de base (float16, sur processeur)
from peft import PeftModel
base = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float16, device_map="cpu")
merged = PeftModel.from_pretrained(base, ADAPTER).merge_and_unload()
merged.save_pretrained(f"/tmp/merged", safe_serialization=True)
del base, merged
# Fichiers du tokenizer d'origine : ceux réécrits par transformers 5 font échouer convert_hf_to_gguf
# (« 'list' object has no attribute 'keys' »).
from huggingface_hub import snapshot_download
src = snapshot_download(MODEL_ID, allow_patterns=["tokenizer*", "vocab.json", "merges.txt", "special_tokens_map.json",
                                                  "generation_config.json"])
for f in os.listdir(src):
    if os.path.isfile(os.path.join(src, f)):
        shutil.copy(os.path.join(src, f), f"/tmp/merged/{f}")
print(sorted(os.listdir(f"/tmp/merged")))'''

GGUF_CELL = '''# Conversion en GGUF pour llama.cpp (processeur du portable)
!git clone -q --depth 1 https://github.com/ggml-org/llama.cpp /kaggle/working/llama.cpp
!pip install -q -r /kaggle/working/llama.cpp/requirements/requirements-convert_hf_to_gguf.txt
!pip uninstall -y -q torchao
!python /kaggle/working/llama.cpp/convert_hf_to_gguf.py /tmp/merged --outfile /tmp/{NAME}-f16.gguf --outtype f16
!rm -rf /tmp/merged && df -h /tmp /kaggle/working
# llama-quantize refuse de recompresser un fichier déjà en q8_0 : on part du f16. Modèle fusionné et f16 (8 Go
# chacun) dans /tmp : /kaggle/working est limité à ~20 Go (« Not enough free space »).
!cd /kaggle/working/llama.cpp && cmake -B build -DGGML_CUDA=OFF -DLLAMA_CURL=OFF > /dev/null && cmake --build build --target llama-quantize -j 4 > /dev/null
!/kaggle/working/llama.cpp/build/bin/llama-quantize /tmp/{NAME}-f16.gguf /kaggle/working/{NAME}-q4_k_m.gguf Q4_K_M
!/kaggle/working/llama.cpp/build/bin/llama-quantize /tmp/{NAME}-f16.gguf /kaggle/working/{NAME}-q8_0.gguf Q8_0
!rm -f /tmp/{NAME}-f16.gguf
!rm -rf /kaggle/working/llama.cpp && ls -lh /kaggle/working/*.gguf'''


NB_LLM = [
    ("md", "# DALIL : modèle de langage affiné par LoRA (variante D, section 6.6)\n\n"
           "Paramètres Kaggle : **GPU T4** (ou P100), **Internet activé**. Entrée : `data/processed/llm/` produit par "
           "`python ml/build_llm_dataset.py` (relancer ce script après la traduction pour profiter du corpus). "
           "Sortie : fichier GGUF servi sur le portable par llama.cpp (`ml/kaggle/README.md`).\n\n"
           "Gemma 3 demande d'accepter sa licence sur Hugging Face et un jeton `HF_TOKEN` dans les secrets Kaggle."),
    ("code", SETUP),
    ("code", PIP_LLM),
    ("code", '''MODEL_ID = "Qwen/Qwen3-4B-Instruct-2507"   # à comparer : "google/gemma-3-4b-it", "Qwen/Qwen3-8B" (variante plus lourde)
NAME = "dalil-" + MODEL_ID.split("/")[-1].lower()
OUT = f"/kaggle/working/{NAME}"
ADAPTER = f"{OUT}/adapter"
EPOCHS, LR, MAX_LEN = 1, 2e-4, 2048
N_EVAL = 100   # exemples de validation générés à la fin (la génération est lente)
MAX_TRAIN_H, MAX_EVAL_MIN = 3.5, 30   # garde-fous : la session Kaggle s'arrête à 12 h, on garde de la marge'''),
    ("code", '''# Un seul GPU visible, avant le premier import de torch : SFTTrainer refuse nn.DataParallel (T4 x2).
os.environ["CUDA_VISIBLE_DEVICES"] = "0"
import torch
from datasets import load_dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, TrainerCallback
from trl import SFTConfig, SFTTrainer

data = load_dataset("json", data_files={"train": "data/processed/llm/train.jsonl", "val": "data/processed/llm/val.jsonl"})
tok = AutoTokenizer.from_pretrained(MODEL_ID)
bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16,
                         bnb_4bit_use_double_quant=True)
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, quantization_config=bnb, device_map={"": 0}, dtype=torch.float16)
lora = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
                  target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
# Les GPU T4 et P100 ne gèrent pas le bfloat16. TRL active bf16 par défaut : on le coupe explicitement et on
# entraîne en précision mixte float16, adaptateurs LoRA en float32 (sinon le GradScaler échoue).
# Un seul GPU (device_map {"": 0}) : réparti sur deux T4, le modèle passe son temps à attendre l'autre carte.
# Pas de prepare_model_for_kbit_training : il passe embeddings et tête de sortie en float32, ce qui divise
# la vitesse par plusieurs fois sur T4.
model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
model.enable_input_require_grads()
model = get_peft_model(model, lora)
for param in model.parameters():
    if param.requires_grad:
        param.data = param.data.float()
model.print_trainable_parameters()
cfg = SFTConfig(output_dir=OUT, num_train_epochs=EPOCHS, learning_rate=LR, per_device_train_batch_size=2,
                gradient_accumulation_steps=8, gradient_checkpointing=True,
                gradient_checkpointing_kwargs={"use_reentrant": False}, fp16=True, bf16=False,
                logging_steps=5, logging_first_step=True, disable_tqdm=True,   # journal lisible en direct sur Kaggle
                save_strategy="steps", save_steps=40, save_total_limit=1, eval_strategy="no",
                max_length=MAX_LEN, report_to="none")
class TimeBudget(TrainerCallback):
    """Arrête proprement l'entraînement après MAX_TRAIN_H heures : l'adaptateur est sauvegardé, puis
    l'évaluation et la conversion GGUF tournent quand même. Évite une nuit perdue si le GPU est lent."""
    def on_train_begin(self, args, state, control, **kw):
        self.t0 = time.time()
    def on_step_end(self, args, state, control, **kw):
        if time.time() - self.t0 > MAX_TRAIN_H * 3600:
            print(f"Budget de temps atteint à l'étape {state.global_step}/{state.max_steps} : arrêt de l'entraînement", flush=True)
            control.should_training_stop = True
        return control

trainer = SFTTrainer(model=model, args=cfg, train_dataset=data["train"], eval_dataset=data["val"],
                     processing_class=tok, callbacks=[TimeBudget()])
# SFTTrainer repasse les adaptateurs d'un modèle quantifié en bfloat16 : le GradScaler float16 échoue alors
# (« _amp_foreach_non_finite_check_and_unscale_cuda not implemented for BFloat16 »). On les remet en float32
# après sa construction ; l'optimiseur n'est créé qu'au lancement de train().
for param in trainer.model.parameters():
    if param.requires_grad and param.dtype != torch.float32:
        param.data = param.data.float()
print("types des paramètres entraînés :", Counter(str(p.dtype) for p in trainer.model.parameters() if p.requires_grad))
resume = bool(glob.glob(f"{OUT}/checkpoint-*"))   # reprise après une session interrompue
trainer.train(resume_from_checkpoint=resume)
trainer.save_model(f"{OUT}/adapter")'''),
    ("code", """# Passage en mode génération : sans cela le gradient checkpointing laisse le cache désactivé
# (~50 s par réponse) et le dropout LoRA reste actif.
model.gradient_checkpointing_disable(); model.config.use_cache = True; model.eval()"""),
    ("code", EVAL_CELL),
    ("code", "del model, trainer; torch.cuda.empty_cache()"),
    ("code", MERGE_CELL),
    ("code", GGUF_CELL),
]

NB_FUSION = [
    ("md", "# DALIL : évaluation, fusion et GGUF d'un adaptateur LoRA déjà entraîné (variante D)\n\n"
           "Reprend l'adaptateur produit par le carnet 03 (jeu de données Kaggle `dalil-lora-adapter`, envoyé par "
           "`python ml/kaggle/kaggle_run.py adapter`) sans refaire les 3 h d'entraînement. GPU T4, Internet activé."),
    ("code", SETUP),
    ("code", PIP_LLM),
    ("code", '''MODEL_ID = "Qwen/Qwen3-4B-Instruct-2507"
NAME = "dalil-" + MODEL_ID.split("/")[-1].lower()
OUT = f"/kaggle/working/{NAME}"
N_EVAL, MAX_EVAL_MIN = 100, 40
RUN_EVAL = False   # déjà mesuré le 15/11/2026 : JSON valide 79/79, panne correcte en tête 50/79, candidats respectés 79/79
ADAPTER = next(root for root, _, files in os.walk("/kaggle/input") if "adapter_config.json" in files)
print("adaptateur :", ADAPTER)'''),
    ("code", '''os.environ["CUDA_VISIBLE_DEVICES"] = "0"
import torch
from datasets import load_dataset
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

data = load_dataset("json", data_files={"val": "data/processed/llm/val.jsonl"})
tok = AutoTokenizer.from_pretrained(MODEL_ID)
bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16,
                         bnb_4bit_use_double_quant=True)
if RUN_EVAL:
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, quantization_config=bnb, device_map={"": 0}, dtype=torch.float16)
    model = PeftModel.from_pretrained(model, ADAPTER).eval()'''),
    ("code", "if RUN_EVAL:\n" + textwrap.indent(EVAL_CELL, "    ") + "\n    del model; torch.cuda.empty_cache()"),
    ("code", MERGE_CELL),
    ("code", GGUF_CELL),
]

NB_VECTEURS = [
    ("md", "# DALIL : vecteurs de recherche et modèle de reclassement (étape 8, section 6.1)\n\n"
           "Paramètres Kaggle : **GPU T4**, **Internet activé**. Entrée : `data/processed/kb/chunks.jsonl` "
           "(`python ml/export_kb_chunks.py`). Calcule un vecteur Qwen3-Embedding-0.6B par passage de la base de "
           "connaissances, vérifie la recherche sur quelques requêtes, puis exporte les deux modèles "
           "(Qwen3-Embedding-0.6B et bge-reranker-v2-m3) pour les charger sur le portable.\n\n"
           "Sorties : `chunk_vectors.npy` (float16, normalisés), `chunk_ids.json`, `check_queries.json` (contrôle du "
           "portage), `qwen3-embedding-0.6b.zip`, `bge-reranker-v2-m3.zip`."),
    ("code", SETUP),
    ("code", '!pip install -q -U "transformers>=4.51"'),
    ("code", '''os.environ["CUDA_VISIBLE_DEVICES"] = "0"
import numpy as np
import torch
import torch.nn.functional as F
from transformers import AutoModel, AutoModelForSequenceClassification, AutoTokenizer

EMB_ID, RERANK_ID = "Qwen/Qwen3-Embedding-0.6B", "BAAI/bge-reranker-v2-m3"
MAX_LEN, BATCH = 384, 32
# Instruction devant chaque requête (les passages n'en portent pas). Même chaîne côté portable :
# backend/app/services/diagnosis/embeddings.py
TASK = "Given a description of a car problem, retrieve passages describing the same fault"
rows = [json.loads(l) for l in open("data/processed/kb/chunks.jsonl", encoding="utf-8")]
print(len(rows), "passages")

tok = AutoTokenizer.from_pretrained(EMB_ID, padding_side="left")
model = AutoModel.from_pretrained(EMB_ID, dtype=torch.float16).cuda().eval()


def encode(texts, bs=BATCH, max_len=MAX_LEN):
    """Vecteur du dernier jeton (remplissage à gauche), normalisé : méthode de Qwen3-Embedding."""
    order = sorted(range(len(texts)), key=lambda i: -len(texts[i]))   # lots de longueurs voisines : plus rapide
    out = np.zeros((len(texts), model.config.hidden_size), dtype=np.float16)
    t0 = time.time()
    for s in range(0, len(order), bs):
        idx = order[s:s + bs]
        enc = tok([texts[i] for i in idx], padding=True, truncation=True, max_length=max_len, return_tensors="pt").to("cuda")
        with torch.no_grad():
            h = model(**enc).last_hidden_state[:, -1]
        out[idx] = F.normalize(h.float(), dim=-1).cpu().numpy().astype(np.float16)
        if (s // bs) % 50 == 0:
            print(f"{s}/{len(texts)} ({time.time() - t0:.0f} s)", flush=True)
    return out


def query_text(q):
    return f"Instruct: {TASK}\\nQuery:{q}"'''),
    ("code", '''vectors = encode([r["text"] for r in rows])
np.save("/kaggle/working/chunk_vectors.npy", vectors)
json.dump([r["id"] for r in rows], open("/kaggle/working/chunk_ids.json", "w"))
print(vectors.shape, vectors.dtype, "norme moyenne", float(np.linalg.norm(vectors.astype(np.float32), axis=1).mean()))'''),
    ("code", '''# Contrôle : quelques requêtes du jeu dev, passages les plus proches. Les vecteurs des requêtes sont aussi
# exportés : le portable doit retrouver les mêmes (cosinus ~ 1), sinon son portage de la méthode est faux.
dev = [json.loads(l) for l in open("data/test/dev_fr_synthetique.jsonl", encoding="utf-8")]
queries = [d["text"] for d in dev[:12]]
qv = encode([query_text(q) for q in queries])
sims = qv.astype(np.float32) @ vectors.astype(np.float32).T
for q, s in list(zip(queries, sims))[:4]:
    print("REQUÊTE :", q[:110])
    for j in np.argsort(-s)[:3]:
        print(f"   {s[j]:.3f} [{rows[j]['source']}] {rows[j]['text'][:110]}")
json.dump({"task": TASK, "texts": queries, "vectors": qv.astype(np.float32).tolist()},
          open("/kaggle/working/check_queries.json", "w"), ensure_ascii=False)'''),
    ("code", '''# Reclassement : bge-reranker-v2-m3 sur les 20 passages les plus proches de chaque requête de contrôle
del model; torch.cuda.empty_cache()
rtok = AutoTokenizer.from_pretrained(RERANK_ID)
rmodel = AutoModelForSequenceClassification.from_pretrained(RERANK_ID, dtype=torch.float16).cuda().eval()
for q, s in list(zip(queries, sims))[:3]:
    cand = list(np.argsort(-s)[:20])
    enc = rtok([q] * len(cand), [rows[j]["text"] for j in cand], padding=True, truncation=True, max_length=512,
               return_tensors="pt").to("cuda")
    with torch.no_grad():
        sc = torch.sigmoid(rmodel(**enc).logits.view(-1).float()).cpu().numpy()
    print("REQUÊTE :", q[:110])
    for k in np.argsort(-sc)[:3]:
        print(f"   rerank {sc[k]:.3f} (vecteur {s[cand[k]]:.3f}) [{rows[cand[k]]['source']}] {rows[cand[k]]['text'][:100]}")'''),
    ("code", '''# Export des deux modèles (float16) pour le portable
rmodel.save_pretrained("/kaggle/working/bge-reranker-v2-m3"); rtok.save_pretrained("/kaggle/working/bge-reranker-v2-m3")
emb = AutoModel.from_pretrained(EMB_ID, dtype=torch.float16)
emb.save_pretrained("/kaggle/working/qwen3-embedding-0.6b")
AutoTokenizer.from_pretrained(EMB_ID).save_pretrained("/kaggle/working/qwen3-embedding-0.6b")
for name in ("qwen3-embedding-0.6b", "bge-reranker-v2-m3"):
    shutil.make_archive(f"/kaggle/working/{name}", "zip", f"/kaggle/working/{name}")
    shutil.rmtree(f"/kaggle/working/{name}")
!rm -rf /kaggle/working/dalil && ls -lh /kaggle/working'''),
]


def encoder(config: str, model_id: str = "jhu-clsp/mmBERT-base", set_dir: str = "data/processed/train_set",
            target: str = "part", epochs: int = 3, setup: str | None = None, lr: str = "3e-5") -> list[tuple[str, str]]:
    cells = [(k, setup if (setup and src == SETUP) else src) for k, src in NB_ENCODER]
    return [(k, src.replace("__CONFIG__", config).replace("__MODEL__", model_id).replace("__SET__", set_dir)
             .replace("__TARGET__", target).replace("__EPOCHS__", str(epochs)).replace("__LR__", lr)) for k, src in cells]


# Jeu Kaggle réduit « dalil-camembert » (data/seed, data/test, data/processed/camembert) : pas de backend/.
SETUP_CAMEMBERT = '''import glob, json, os, random, shutil, time
from collections import Counter
# Jeu « dalil-camembert » : un seul dossier data/, que Kaggle peut aplatir à l'extraction. On cherche le dossier
# qui contient seed/ et processed/, et on le recopie sous /kaggle/working/dalil/data.
DATA_IN = next(root for root, dirs, _ in os.walk("/kaggle/input") if "seed" in dirs and "processed" in dirs)
REPO = "/kaggle/working/dalil"
if not os.path.exists(REPO):
    shutil.copytree(DATA_IN, f"{REPO}/data")
os.chdir(REPO)
print(DATA_IN, sorted(os.listdir("data")))'''


NB_SONS = [
    ("md", "# DALIL : sons de moteurs (04/12/2026)\n\n"
           "Jeu privé `dalil-sons` (`python ml/kaggle/kaggle_run.py dataset-sons`) : extraits de 5 s et manifeste de "
           "`ml/audio/assembler_sons.py`. Trois questions : **moteur** (bruit de moteur ou non), **anomalie** (normal ou "
           "anormal), **type** (cliquetis, ratés, courroie…). Deux méthodes comparées sur `val` : (A) AST figé + régression "
           "logistique, (B) AST affiné à trois têtes. `test` (vrais enregistrements) n'est regardé qu'à la fin. "
           "Sorties : `sons_onnx.zip` (modèle retenu, ONNX) et `sons-resultats.json`."),
    ("code", '!pip install -q -U "transformers>=4.48" onnx onnxruntime onnxscript scikit-learn'),
    ("code", '''import csv, json, os, time, wave, zipfile, shutil
from collections import Counter
import numpy as np, torch
SMOKE = int(os.environ.get("DALIL_SMOKE", "0"))     # essai local rapide sur quelques extraits
# Extraits (jeu « dalil-sons ») et manifeste (jeu « dalil-sons-manifeste », petit, renvoyé à part si besoin)
BASE = os.environ.get("DALIL_SONS") or next(r for r, d, f in os.walk("/kaggle/input") if "clips" in d)
MANIF = os.environ.get("DALIL_SONS") and f"{BASE}/manifeste.csv" or next(
    os.path.join(r, "manifeste.csv") for r, d, f in os.walk("/kaggle/input") if "manifeste.csv" in f)
OUT = os.environ.get("DALIL_OUT", "/kaggle/working")
MODEL_ID = "MIT/ast-finetuned-audioset-10-10-0.4593"
dev = "cuda" if torch.cuda.is_available() else "cpu"
rows = list(csv.DictReader(open(MANIF, encoding="utf-8")))
rows = [r for r in rows if r["source"] != "dcase_toycar" or r["split"] == "test"]
if SMOKE:   # quelques extraits de chaque (partie, état, type) : toutes les branches du code sont parcourues
    seen = Counter()
    keep = []
    for r in rows:
        k = (r["split"], r["etat"], r["type"])
        if seen[k] < SMOKE:
            seen[k] += 1
            keep.append(r)
    rows = keep
print(BASE, len(rows), dev, Counter(r["split"] for r in rows))

def read(cid):
    with wave.open(f"{BASE}/clips/{cid}.wav") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768.0'''),
    ("code", '''from transformers import ASTFeatureExtractor, ASTModel
fe = ASTFeatureExtractor.from_pretrained(MODEL_ID)
t0 = time.time()
FEAT = np.zeros((len(rows), 1024, 128), dtype=np.float16)   # spectrogrammes calculés une fois (≈ 256 Ko par extrait)
for i in range(0, len(rows), 64):
    b = rows[i:i + 64]
    FEAT[i:i + len(b)] = fe([read(r["clip_id"]) for r in b], sampling_rate=16000, return_tensors="np")["input_values"]
print("spectrogrammes", FEAT.shape, round(time.time() - t0), "s")
IDX = {s: np.array([i for i, r in enumerate(rows) if r["split"] == s]) for s in ("train", "val", "test")}
real = np.array([r["source"] != "dcase_toycar" for r in rows])
moteur = np.array([int(r["etat"] != "fond") for r in rows])
known = np.array([r["etat"] in ("normal", "anormal") for r in rows])
anom = np.array([int(r["etat"] == "anormal") for r in rows])
tr_types = Counter(r["type"] for r, s in zip(rows, [r["split"] for r in rows]) if r["etat"] == "anormal" and s == "train"
                   and r["type"] != "multiple")
TYPES = sorted([t for t, n in tr_types.items() if n >= (30 if not SMOKE else 1)]) + ["autre"]
typ = np.array([(TYPES.index(r["type"]) if r["type"] in TYPES else TYPES.index("autre"))
                if r["etat"] == "anormal" and r["type"] != "multiple" else -1 for r in rows])
print("types", TYPES, tr_types)'''),
    ("code", '''from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def metrics(p_mot, p_anom, p_typ, idx):
    """Mêmes mesures pour les deux méthodes. idx : indices de la partie mesurée (extraits réels)."""
    i = idx[real[idx]]
    out = {"moteur_bal_acc": round(float(balanced_accuracy_score(moteur[i], p_mot[i] > 0.5)), 3)}
    k = i[known[i]]
    if len(set(anom[k])) > 1:
        out["anomalie_auc"] = round(float(roc_auc_score(anom[k], p_anom[k])), 3)
        out["anomalie_bal_acc"] = round(float(balanced_accuracy_score(anom[k], p_anom[k] > 0.5)), 3)
        out["anomalie_par_source"] = {}
        for src in sorted({rows[j]["source"] for j in k}):
            kk = np.array([j for j in k if rows[j]["source"] == src])
            out["anomalie_par_source"][src] = {"n": int(len(kk)), "justes": round(float(np.mean((p_anom[kk] > 0.5) == anom[kk])), 3),
                "auc": round(float(roc_auc_score(anom[kk], p_anom[kk])), 3) if len(set(anom[kk])) > 1 else None}
    t = i[typ[i] >= 0]
    if len(t):
        order = np.argsort(-p_typ[t], axis=1)
        out["type_top1"] = round(float(np.mean(order[:, 0] == typ[t])), 3)
        out["type_top3"] = round(float(np.mean([typ[j] in o[:3] for j, o in zip(t, order)])), 3)
        out["type_bal_acc"] = round(float(balanced_accuracy_score(typ[t], order[:, 0])), 3)
        out["type_top1_par_type"] = {TYPES[c]: round(float(np.mean(order[typ[t] == c, 0] == c)), 2) for c in sorted(set(typ[t]))}
        out["type_n"] = {TYPES[c]: int(np.sum(typ[t] == c)) for c in sorted(set(typ[t]))}
    toy = idx[~real[idx]]
    if len(toy) and len(set(anom[toy])) > 1:
        out["dcase_miniature_auc"] = round(float(roc_auc_score(anom[toy], p_anom[toy])), 3)
    out["score"] = round(float(np.mean([out["moteur_bal_acc"], out.get("anomalie_auc", 0), out.get("type_bal_acc", 0)])), 3)
    return out

# --- Méthode A : AST figé + régression logistique
enc = ASTModel.from_pretrained(MODEL_ID).to(dev).eval()
EMB = np.zeros((len(rows), 768), dtype=np.float32)
with torch.no_grad(), torch.autocast(dev, enabled=dev == "cuda"):
    for i in range(0, len(rows), 32):
        x = torch.from_numpy(FEAT[i:i + 32].astype(np.float32)).to(dev)
        EMB[i:i + 32] = enc(input_values=x).last_hidden_state.mean(1).float().cpu().numpy()

def fit(mask_tr, y, mask_va, scorer):
    best = None
    for C in (0.01, 0.03, 0.1, 0.3, 1.0):
        m = make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=3000, class_weight="balanced"))
        m.fit(EMB[mask_tr], y[mask_tr])
        s = scorer(m, mask_va)
        if best is None or s > best[0]:
            best = (s, C, m)
    return best[2]

tr, va = IDX["train"][real[IDX["train"]]], IDX["val"][real[IDX["val"]]]
mA_mot = fit(tr, moteur, va, lambda m, v: balanced_accuracy_score(moteur[v], m.predict(EMB[v])))
trk, vak = tr[known[tr]], va[known[va]]
mA_anom = fit(trk, anom, vak, lambda m, v: roc_auc_score(anom[v], m.predict_proba(EMB[v])[:, 1]))
trt, vat = tr[typ[tr] >= 0], va[typ[va] >= 0]
mA_typ = fit(trt, typ, vat, lambda m, v: balanced_accuracy_score(typ[v], m.predict(EMB[v])))

def proba_A(idx):
    pm, pa = np.zeros(len(rows)), np.zeros(len(rows))
    pt = np.zeros((len(rows), len(TYPES)))
    pm[idx] = mA_mot.predict_proba(EMB[idx])[:, 1]
    pa[idx] = mA_anom.predict_proba(EMB[idx])[:, 1]
    full = np.zeros((len(idx), len(TYPES)))
    full[:, mA_typ.classes_] = mA_typ.predict_proba(EMB[idx])
    pt[idx] = full
    return pm, pa, pt

resA_val = metrics(*proba_A(IDX["val"]), IDX["val"])
print("A val", json.dumps(resA_val, ensure_ascii=False))'''),
    ("code", '''# --- Méthode B : AST affiné, trois têtes (moteur, anomalie, type), pertes masquées
import torch.nn as nn
class Heads(nn.Module):
    def __init__(self):
        super().__init__()
        self.enc = ASTModel.from_pretrained(MODEL_ID)
        self.mot, self.anom, self.typ = nn.Linear(768, 1), nn.Linear(768, 1), nn.Linear(768, len(TYPES))
    def forward(self, input_values):
        h = self.enc(input_values=input_values).last_hidden_state.mean(1)
        return torch.sigmoid(self.mot(h)).squeeze(-1), torch.sigmoid(self.anom(h)).squeeze(-1), torch.softmax(self.typ(h), -1)

net = Heads().to(dev)
EPOCHS, BATCH = (5, 16) if not SMOKE else (1, 4)
opt = torch.optim.AdamW([{"params": net.enc.parameters(), "lr": 2e-5},
                         {"params": [*net.mot.parameters(), *net.anom.parameters(), *net.typ.parameters()], "lr": 1e-3}],
                        weight_decay=0.01)
train_idx = IDX["train"][real[IDX["train"]]]
w_anom = torch.tensor(np.sum(anom[train_idx][known[train_idx]] == 0) / max(1, np.sum(anom[train_idx][known[train_idx]] == 1)), device=dev)
tc = np.bincount(typ[train_idx][typ[train_idx] >= 0], minlength=len(TYPES)).astype(float)
w_typ = torch.tensor(tc.sum() / np.maximum(tc, 1) / len(TYPES), dtype=torch.float32, device=dev)
scaler = torch.amp.GradScaler(enabled=dev == "cuda")

def spec_augment(x):
    """Masques de temps et de fréquence (SpecAugment) : le modèle n'apprend pas un enregistrement par cœur."""
    x = x.clone()
    for b in range(x.shape[0]):
        t0 = np.random.randint(0, 1024 - 100); x[b, t0:t0 + np.random.randint(0, 100), :] = 0
        f0 = np.random.randint(0, 128 - 24); x[b, :, f0:f0 + np.random.randint(0, 24)] = 0
    return x

def predict_B(idx):
    net.eval()
    pm, pa = np.zeros(len(rows)), np.zeros(len(rows))
    pt = np.zeros((len(rows), len(TYPES)))
    with torch.no_grad(), torch.autocast(dev, enabled=dev == "cuda"):
        for i in range(0, len(idx), 32):
            j = idx[i:i + 32]
            m, a, t = net(torch.from_numpy(FEAT[j].astype(np.float32)).to(dev))
            pm[j], pa[j], pt[j] = m.float().cpu().numpy(), a.float().cpu().numpy(), t.float().cpu().numpy()
    return pm, pa, pt

bce = nn.BCELoss(reduction="none")
best = (-1, None, None)
for ep in range(EPOCHS):
    net.train(); np.random.shuffle(train_idx); t0 = time.time()
    for i in range(0, len(train_idx), BATCH):
        j = train_idx[i:i + BATCH]
        x = spec_augment(torch.from_numpy(FEAT[j].astype(np.float32)).to(dev))
        ym = torch.tensor(moteur[j], dtype=torch.float32, device=dev)
        ya = torch.tensor(anom[j], dtype=torch.float32, device=dev)
        ka = torch.tensor(known[j], dtype=torch.float32, device=dev)
        yt = torch.tensor(typ[j], device=dev)
        with torch.autocast(dev, enabled=dev == "cuda"):
            m, a, t = net(x)
        m, a, t = m.float().clamp(1e-6, 1 - 1e-6), a.float().clamp(1e-6, 1 - 1e-6), t.float()
        loss = bce(m, ym).mean()
        wa = torch.where(ya > 0, w_anom, torch.ones_like(ya)) * ka
        loss = loss + (bce(a, ya) * wa).sum() / ka.sum().clamp(min=1)
        mt = yt >= 0
        if mt.any():
            loss = loss + nn.functional.nll_loss(torch.log(t[mt] + 1e-8), yt[mt], weight=w_typ)
        opt.zero_grad(); scaler.scale(loss).backward(); scaler.step(opt); scaler.update()
    r = metrics(*predict_B(IDX["val"]), IDX["val"])
    print(f"époque {ep}: {round(time.time() - t0)} s", json.dumps(r, ensure_ascii=False), flush=True)
    if r["score"] > best[0]:
        best = (r["score"], ep, {k: v.detach().cpu().clone() for k, v in net.state_dict().items()}, r)
net.load_state_dict(best[2])
resB_val = best[3]
print("B meilleure époque", best[1], json.dumps(resB_val, ensure_ascii=False))'''),
    ("code", '''# --- Choix sur val, mesure sur test (une seule fois), export ONNX
winner = "B_affine" if resB_val["score"] > resA_val["score"] else "A_fige"
res = {"types": TYPES, "extraits": len(rows), "A_fige": {"val": resA_val, "test": metrics(*proba_A(IDX["test"]), IDX["test"])},
       "B_affine": {"val": resB_val, "test": metrics(*predict_B(IDX["test"]), IDX["test"]), "meilleure_epoque": best[1]},
       "retenu": winner}
json.dump(res, open(f"{OUT}/sons-resultats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))

exp = f"{OUT}/sons_onnx"
os.makedirs(exp, exist_ok=True)
net.eval().float().cpu()
torch.onnx.export(net, (torch.zeros(1, 1024, 128),), f"{exp}/model.onnx", input_names=["input_values"],
                  output_names=["moteur", "anomalie", "type"], dynamic_axes={"input_values": {0: "b"}}, opset_version=17,
                  dynamo=False)
fe.save_pretrained(exp)
json.dump({"types": TYPES, "model_id": MODEL_ID, "methode": "B_affine", "retenu_sur_val": winner,
           "version": "sons-ast-3tetes-" + time.strftime("%Y%m%d")}, open(f"{exp}/labels.json", "w", encoding="utf-8"), ensure_ascii=False)
import joblib
joblib.dump({"moteur": mA_mot, "anomalie": mA_anom, "type": mA_typ, "types": TYPES}, f"{exp}/methode_A_fige.joblib")
shutil.make_archive(f"{OUT}/sons_onnx", "zip", exp)
print("export", os.listdir(exp))'''),
]


# 04/12/2026 : le carnet 06 a retenu la méthode A (AST figé) mais son export ONNX a échoué (GELU remplacé par un noyau
# CUDA du Hub, introuvable sur CPU). 06b refait la méthode A seule, plus vite (spectrogrammes sur 4 processus), et sort
# les têtes (normalisation + régressions) en JSON : `python ml/audio/exporter_sons_onnx.py` assemble l'ONNX ici.
_SPECTRO_PARALLELE = NB_SONS[3][1].replace(
    '''for i in range(0, len(rows), 64):
    b = rows[i:i + 64]
    FEAT[i:i + len(b)] = fe([read(r["clip_id"]) for r in b], sampling_rate=16000, return_tensors="np")["input_values"]''',
    '''from multiprocessing import Pool
def _spectro(i):
    b = rows[i:i + 64]
    return i, fe([read(r["clip_id"]) for r in b], sampling_rate=16000, return_tensors="np")["input_values"].astype(np.float16)
with Pool(os.cpu_count() or 2) as pool:
    for i, f in pool.imap_unordered(_spectro, range(0, len(rows), 64)):
        FEAT[i:i + len(f)] = f''')
assert _SPECTRO_PARALLELE != NB_SONS[3][1]
NB_SONS_A = [
    ("md", "# DALIL : sons de moteurs, méthode A seule (04/12/2026)\n\nMêmes données, mêmes mesures que `06_sons` ; la "
           "méthode A (AST figé + régressions logistiques) y a été retenue sur `val`. Sorties : `sons_tetes_A.json` "
           "(normalisation et coefficients des trois régressions) et `sons-resultats-A.json`."),
    NB_SONS[1], NB_SONS[2], ("code", _SPECTRO_PARALLELE), NB_SONS[4],
    ("code", '''def tete(m):
    sc, lr = m.named_steps["standardscaler"], m.named_steps["logisticregression"]
    return {"mean": sc.mean_.tolist(), "scale": sc.scale_.tolist(), "coef": lr.coef_.tolist(),
            "intercept": lr.intercept_.tolist(), "classes": [int(c) for c in lr.classes_], "C": float(lr.C)}
res = {"types": TYPES, "extraits": len(rows), "val": resA_val, "test": metrics(*proba_A(IDX["test"]), IDX["test"])}
json.dump(res, open(f"{OUT}/sons-resultats-A.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# Contrôle de l'export : 8 extraits de test et leurs probabilités, que l'ONNX assemblé doit retrouver
chk = IDX["test"][real[IDX["test"]]][:8]
pm, pa, pt = proba_A(chk)
json.dump({"types": TYPES, "model_id": MODEL_ID, "pooling": "mean_last_hidden_state",
           "moteur": tete(mA_mot), "anomalie": tete(mA_anom), "type": tete(mA_typ),
           "controle": {"clip_id": [rows[i]["clip_id"] for i in chk], "moteur": pm[chk].tolist(),
                        "anomalie": pa[chk].tolist(), "type": pt[chk].tolist()}},
          open(f"{OUT}/sons_tetes_A.json", "w", encoding="utf-8"))
print(json.dumps(res, ensure_ascii=False, indent=1))'''),
]

# 25/12/2026 : un grand modèle ouvert lit les discussions entières (ml/kaggle/professeur.py, jeu « dalil-discussions »)
# Ordre de lecture : cas vérifiés (mesure immédiate) et discussions où l'auteur annonce une solution, cas anglais des pièces
# rares, discussions où l'auteur revient, reste des cas anglais, puis discussions sans retour de l'auteur
PLAN = [("a_lire.jsonl", 0, 13605), ("a_lire_en.jsonl", 0, 9590), ("a_lire.jsonl", 13605, 48966),
        ("a_lire_en.jsonl", 9590, None), ("a_lire.jsonl", 48966, None)]
# Seconde vague : ce que les carnets a et b n'ont pas eu le temps de lire (42 683 discussions, dans cet ordre)
SUITE = [("a_lire_plus.jsonl", 0, None), ("a_lire_en.jsonl", 10356, None), ("a_lire.jsonl", 48966, None)]
RESTE = [("a_lire.jsonl", 55461, None)]   # ce que c n'a pas lu
# second juge (Qwen, TPU) : tout relire, le français d'abord
TOUT = [("a_lire.jsonl", 0, None), ("a_lire_plus.jsonl", 0, None), ("a_lire_en.jsonl", 0, None)]


def professeur(juge: str, essais: list[tuple], lot: tuple | None = None, heures: float = 11.2,
               plan: list[tuple] | None = None) -> list[tuple[str, str]]:
    return [
        ("md", f"# DALIL : lecture des discussions par le professeur ({juge})\n\nParamètres Kaggle : **GPU T4 x2**, "
               "**Internet activé**. Voir `ml/README.md` ; code : `ml/kaggle/professeur.py`."),
        ("code", (HERE / "professeur.py").read_text(encoding="utf-8")),
        ("code", f"main({juge!r}, {essais!r}, lot={lot!r}, heures={heures}, plan={plan!r})"),
    ]


def professeur_tpu(essais: list[tuple], **options) -> list[tuple[str, str]]:
    code = "".join((HERE / f).read_text(encoding="utf-8") + "\n\n" for f in ("professeur.py", "professeur_tpu.py"))
    args = ", ".join(f"{k}={v!r}" for k, v in options.items())
    return [("md", "# DALIL : lecture des discussions par le professeur (TPU)\n\nParamètres Kaggle : **TPU v5e-8**, "
                   "**Internet activé**. Code : `ml/kaggle/professeur.py` et `professeur_tpu.py`."),
            ("code", code), ("code", f"main_tpu({essais!r}{', ' + args if args else ''})")]


def questions_tpu(**options) -> list[tuple[str, str]]:
    code = "".join((HERE / f).read_text(encoding="utf-8") + "\n\n" for f in ("professeur.py", "professeur_tpu.py", "questions_tpu.py"))
    return [("md", "# DALIL : réponses des conducteurs aux questions de précision (TPU)\n\nParamètres Kaggle : **TPU v5e-8**, "
                   "**Internet activé**. Code : `ml/kaggle/questions_tpu.py`."),
            ("code", code), ("code", f"main_questions({', '.join(f'{k}={v!r}' for k, v in options.items())})")]


def expert_tpu(**options) -> list[tuple[str, str]]:
    code = "".join((HERE / f).read_text(encoding="utf-8") + "\n\n" for f in ("professeur.py", "professeur_tpu.py", "expert_tpu.py"))
    return [("md", "# DALIL : épreuve du grand modèle, question seule (TPU)\n\nParamètres Kaggle : **TPU v5e-8**, "
                   "**Internet activé**. Code : `ml/kaggle/expert_tpu.py`."),
            ("code", code), ("code", f"main_expert({', '.join(f'{k}={v!r}' for k, v in options.items())})")]


def expert_gpu(modes: list[str], **options) -> list[tuple[str, str]]:
    code = "".join((HERE / f).read_text(encoding="utf-8") + "\n\n" for f in ("professeur.py", "expert_tpu.py", "expert_gpu.py"))
    return [("md", "# DALIL : épreuve du grand modèle, question seule (GPU)\n\nParamètres Kaggle : **GPU T4 x2**, "
                   "**Internet activé**. Code : `ml/kaggle/expert_gpu.py`."),
            ("code", code), ("code", f"main_expert_gpu({modes!r}{''.join(f', {k}={v!r}' for k, v in options.items())})")]


def eleve(par_carte: list[list[str]]) -> list[tuple[str, str]]:
    """Un ou plusieurs entraînements de ml/kaggle/eleve.py à la suite sur chaque carte, les deux cartes en même temps."""
    return [
        ("md", "# DALIL : entraînement de l'élève\n\nParamètres Kaggle : **GPU T4 x2**, **Internet activé**. "
               "Code : `ml/kaggle/eleve.py`."),
        ("code", '!pip install -q -U "transformers>=4.48" accelerate onnx onnxruntime'),
        ("code", "%%writefile /kaggle/working/eleve.py\n" + (HERE / "eleve.py").read_text(encoding="utf-8")),
        ("code", f"""import subprocess, threading
PAR_CARTE = {par_carte!r}

ECHECS = []

def carte(k, essais):
    for i, options in enumerate(essais):
        with subprocess.Popen(f"CUDA_VISIBLE_DEVICES={{k}} TOKENIZERS_PARALLELISM=true python -u /kaggle/working/eleve.py {{options}}",
                              shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as p:
            for ligne in p.stdout:
                if "it/s" not in ligne and "Warning" not in ligne:
                    print(f"[{{k}}]", ligne.rstrip(), flush=True)
        print(f"[{{k}}] fin de l'essai {{i}} : code {{p.returncode}}", flush=True)
        if p.returncode:
            ECHECS.append(options)

fils = [threading.Thread(target=carte, args=(k, e)) for k, e in enumerate(PAR_CARTE)]
[t.start() for t in fils]; [t.join() for t in fils]
if ECHECS:   # le carnet finit en erreur (les modèles réussis restent récupérables), au lieu de paraître réussi
    raise SystemExit(f"essais arrêtés : {{ECHECS}}")"""),
    ]


NOTEBOOKS = {
    # deux élèves en même temps : l'un lit d'abord les forums (mots masqués), l'autre part du modèle français tel quel.
    # Version 7 (28/12/2026) : étiquettes des deux juges. Deux questions : lire le message entier (512) aide-t-il, un message
    # sur cinq étant coupé à 256 ? Les fréquences réelles des pièces (--equilibre 0) redonnent-elles les anciennes pièces ?
    # (déjà vu : les étiquettes « probables » aident ; renforcer les pièces rares, le bruit ou une autre graine : rien de net)
    # Premier passage : v2 (512) et v2_256 finis ; 512 aide un peu (validation, 3 premières : 71,2 % contre 69,6 %). Les deux
    # av2 avaient débordé de la mémoire de la carte : relancés seuls le 29/12, un par carte (lots coupés, « portions »).
    # Résultat : aucun gain net sur la version 6, version 7 non retenue (ml/README.md).
    "08_eleve": eleve([["--modele almanach/camembertav2-base --nom av2 --epoques 5 --lr 3e-5 --bruit 0.35 --longueur 512"],
                       ["--modele almanach/camembertav2-base --nom av2_freq --epoques 5 --lr 3e-5 --bruit 0.35 --longueur 512 "
                        "--equilibre 0"]]),
    # Essai du 01/01/2027 : modèles deux à trois fois plus gros, et modèles multilingues (ils lisent l'arabe sans traduction).
    "08_eleve_grands": eleve([
        ["--modele intfloat/multilingual-e5-base --nom e5_base --epoques 4 --lr 4e-5 --bruit 0.35",
         "--modele almanach/camembert-large --nom cam_large --epoques 4 --lr 2e-5 --bruit 0.35 --grand 4"],
        ["--modele jhu-clsp/mmBERT-base --nom mmbert --epoques 4 --lr 5e-5 --bruit 0.35 --grand 1.5",
         "--modele intfloat/multilingual-e5-large --nom e5_large --epoques 4 --lr 2e-5 --bruit 0.35 --grand 4"]]),
    # français + darija + arabe (ml/preparer_eleve_darija.py) : modèle multilingue général, et petit encodeur algérien
    "08_eleve_darija": eleve([["--modele intfloat/multilingual-e5-base --nom e5_dz --epoques 4 --lr 4e-5 --bruit 0.25"],
                              ["--modele nasrellahkharroubi/DarijaDZ_Encoder --nom darijadz --epoques 5 --lr 5e-5 --bruit 0.25"]]),
    "07_professeur_essai_tpu": professeur_tpu([("direct", None, 0, 300), ("reflechi", "low", 0, 300)], heures=2.5),
    # calibrage : 300 cas déjà vérifiés à la main, avec et sans preuve recopiée
    "07_professeur_essai_qwen4": professeur("qwen4", [("preuve", 16, True, 0, 300), ("sans", 24, False, 0, 300)], heures=1.5),
    "07_professeur_essai_gemma4": professeur("gemma4", [("preuve", 16, True, 0, 300), ("sans", 24, False, 0, 300)], heures=1.5),
    # lecture complète, partagée entre deux carnets (numéros pairs et impairs)
    "07_professeur_a": professeur("gemma4", [("a", 16, True, 0, None)], lot=(0, 2), plan=PLAN),
    "07_professeur_b": professeur("gemma4", [("b", 16, True, 0, None)], lot=(1, 2), plan=PLAN),
    "07_professeur_c": professeur("gemma4", [("c", 16, True, 0, None)], heures=4.85, plan=SUITE),   # fin du quota du 25/12
    # troisième vague (26/12/2026) : le reste, avec les 24 pièces ajoutées à la liste
    "07_professeur_d": professeur("gemma4", [("d", 16, True, 0, None)], lot=(0, 2), plan=RESTE),
    "07_professeur_e": professeur("gemma4", [("e", 16, True, 0, None)], lot=(1, 2), plan=RESTE),
    "07_professeur_tpu": professeur_tpu([("complet", None, 0, None)], heures=8.6, plan=TOUT),
    "09_questions_tpu": questions_tpu(heures=6.0),   # 29/12/2026 : que répondent les conducteurs aux questions de précision ?
    "10_expert_gpu": expert_gpu(["darija", "seul", "cas", "analyse_cas", "titre", "titre_cas"]),
    **{f"11_darija_{x}": expert_gpu(["darija"], places=24, contexte=2048, heures=8.0, lot=(i, 2)) for i, x in enumerate("ab")},
    "10_expert_tpu": expert_tpu(heures=5.0),   # 01/01/2027 : que répond un grand modèle avec la question seule ?
    "01_traduction": NB_TRANSLATE,
    "02_encodeur_fr": encoder("fr"),          # variante B sur textes traduits (après le carnet 01)
    "02_encodeur_enfr": encoder("en+fr"),     # variante B par transfert multilingue (sans traduction)
    "02_encodeur_camembert": encoder("set", "almanach/camembert-base"),  # variante B sur le jeu commun (L'Argus inclus)
    # 27/11/2026 : deux niveaux, comme en service (ml/kaggle/build_camembert_sets.py)
    "02_camembert_familles": encoder("set", "almanach/camembert-base", "data/processed/camembert/familles", "family", 3,
                                     SETUP_CAMEMBERT),
    # 916 exemples seulement : 10 époques à 3e-5 laissaient le modèle loin du but (dev 40 %, 27/11/2026)
    "02_camembert_pieces": encoder("set", "almanach/camembert-base", "data/processed/camembert/pieces", "part", 40,
                                   SETUP_CAMEMBERT, "6e-5"),
    "03_lora_llm": NB_LLM,
    "04_fusion_gguf": NB_FUSION,   # reprise après le 03 : évaluation, fusion, GGUF
    "05_vecteurs": NB_VECTEURS,    # étape 8 : vecteurs de recherche + modèle de reclassement
    "06_sons": NB_SONS,            # 04/12/2026 : sons de moteurs (jeu « dalil-sons »)
    "06b_sons_A": NB_SONS_A,       # méthode A seule, têtes en JSON (ONNX assemblé par ml/audio/exporter_sons_onnx.py)
}


def notebook(cells: list[tuple[str, str]]) -> dict:
    out = []
    for kind, src in cells:
        cell = {"cell_type": "markdown" if kind == "md" else "code", "metadata": {}, "source": src.splitlines(keepends=True)}
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        out.append(cell)
    return {"cells": out, "nbformat": 4, "nbformat_minor": 5,
            "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                         "language_info": {"name": "python"}, "kaggle": {"accelerator": "gpu", "isInternetEnabled": True}}}


def main() -> None:
    for name, cells in NOTEBOOKS.items():
        path = HERE / f"{name}.ipynb"
        path.write_text(json.dumps(notebook(cells), ensure_ascii=False, indent=1), encoding="utf-8")
        print("écrit", path)


if __name__ == "__main__":
    main()
