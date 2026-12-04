#!/bin/sh
# Durcissement du serveur de DALIL (Debian ou Ubuntu), à lancer UNE fois en root le jour de l'installation, depuis le
# dossier deploy/ (docs/securite.md, « Reste à faire »). Rejouable : chaque étape vérifie avant d'agir.
#   sudo ./durcir-serveur.sh
# Avant de le lancer : votre clé SSH publique est déjà dans ~/.ssh/authorized_keys de votre utilisateur (sinon la
# connexion par mot de passe, coupée ici, vous enfermerait dehors). Le script s'arrête s'il n'en trouve aucune.
#
# Fait :
#   1. mises à jour de sécurité automatiques (unattended-upgrades) ;
#   2. pare-feu ufw : seulement SSH (22), http (80) et https (443, tcp et udp pour HTTP/3) ;
#   3. SSH : clé seulement, connexion root interdite, 3 essais par connexion ;
#   4. fail2ban : une adresse qui rate SSH 5 fois en 10 minutes est bannie 1 heure ;
#   5. sauvegarde chiffrée chaque nuit à 3 h (sauvegarde.sh) et restauration d'essai le 1er de chaque mois
#      (verifier-sauvegarde.sh), journal dans deploy/sauvegardes/journal.txt.
set -eu
[ "$(id -u)" -eq 0 ] || { echo "À lancer en root (sudo)."; exit 1; }
cd "$(dirname "$0")"
DEPLOY=$(pwd)

# Garde-fou : une clé SSH doit exister, sinon couper les mots de passe enfermerait l'administrateur dehors
if ! ls /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys 2>/dev/null | xargs -r grep -l "ssh-" >/dev/null 2>&1; then
  echo "Aucune clé SSH trouvée (authorized_keys) : ajoutez la vôtre avant (ssh-copy-id), puis relancez."
  exit 1
fi

export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q unattended-upgrades ufw fail2ban gnupg

# 1. Mises à jour de sécurité automatiques
dpkg-reconfigure -f noninteractive unattended-upgrades
cat > /etc/apt/apt.conf.d/20auto-upgrades <<'EOF'
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
APT::Periodic::AutocleanInterval "7";
EOF

# 2. Pare-feu
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 443/udp
ufw --force enable

# 3. SSH : clé seulement, pas de root
mkdir -p /etc/ssh/sshd_config.d
cat > /etc/ssh/sshd_config.d/90-dalil.conf <<'EOF'
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
MaxAuthTries 3
X11Forwarding no
EOF
sshd -t && (systemctl reload ssh 2>/dev/null || systemctl reload sshd)

# 4. fail2ban sur SSH
cat > /etc/fail2ban/jail.d/dalil.local <<'EOF'
[sshd]
enabled = true
maxretry = 5
findtime = 10m
bantime = 1h
EOF
systemctl enable --now fail2ban
systemctl restart fail2ban

# 5. Sauvegardes programmées (la phrase de chiffrement doit être dans deploy/.env : DALIL_BACKUP_PASSPHRASE)
chmod 700 "$DEPLOY/sauvegarde.sh" "$DEPLOY/verifier-sauvegarde.sh"
mkdir -p "$DEPLOY/sauvegardes" && chmod 700 "$DEPLOY/sauvegardes"
crontab -l 2>/dev/null | grep -v "dalil-sauvegarde" > /tmp/dalil-cron || true
echo "0 3 * * * cd $DEPLOY && ./sauvegarde.sh >> sauvegardes/journal.txt 2>&1 # dalil-sauvegarde" >> /tmp/dalil-cron
echo "30 4 1 * * cd $DEPLOY && ./verifier-sauvegarde.sh >> sauvegardes/journal.txt 2>&1 # dalil-sauvegarde" >> /tmp/dalil-cron
crontab /tmp/dalil-cron && rm -f /tmp/dalil-cron

echo "Serveur durci. Vérifier : ufw status ; fail2ban-client status sshd ; crontab -l"
echo "Reste à faire à la main : copier deploy/sauvegardes/ sur une autre machine (et une copie hors ligne)."
