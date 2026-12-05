-- DALIL : modèle physique des données (MPD), PostgreSQL 16 + PostGIS + pgvector
-- Généré depuis backend/app/models.py par docs/memoire/sources/generer_mld_mpd.py : ne pas modifier à la main.
-- En service, la base est créée par les migrations Alembic (backend/alembic/versions, 0001 à 0031) ;
-- ce script en donne l'état final, table par table, dans l'ordre des dépendances.

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS vector;

-- Référentiel des véhicules : brands
CREATE TABLE brands (
	id SERIAL NOT NULL, 
	name VARCHAR(60) NOT NULL, 
	country VARCHAR(40), 
	priority INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (name)
);

-- Pièces et connaissances de diagnostic : dtc_codes
CREATE TABLE dtc_codes (
	code VARCHAR(8) NOT NULL, 
	title_fr VARCHAR(255) NOT NULL, 
	title_en VARCHAR(255), 
	description TEXT, 
	causes JSON NOT NULL, 
	symptoms JSON NOT NULL, 
	source VARCHAR(40) NOT NULL, 
	PRIMARY KEY (code)
);

-- Pièces et connaissances de diagnostic : faults
CREATE TABLE faults (
	id SERIAL NOT NULL, 
	slug VARCHAR(80) NOT NULL, 
	name_fr VARCHAR(160) NOT NULL, 
	system VARCHAR(40) NOT NULL, 
	severity VARCHAR(20) NOT NULL, 
	description TEXT, 
	do_not_drive BOOLEAN NOT NULL, 
	fuel VARCHAR(20), 
	PRIMARY KEY (id), 
	UNIQUE (slug)
);

-- Pièces et connaissances de diagnostic : knowledge_chunks
CREATE TABLE knowledge_chunks (
	id SERIAL NOT NULL, 
	source VARCHAR(60) NOT NULL, 
	lang VARCHAR(5) NOT NULL, 
	text TEXT NOT NULL, 
	text_original TEXT, 
	embedding VECTOR(1024), 
	metadata JSON, 
	license VARCHAR(60) NOT NULL, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_knowledge_chunks_source ON knowledge_chunks (source);

-- Comptes, sécurité et notifications : media_blobs
CREATE TABLE media_blobs (
	name VARCHAR(40) NOT NULL, 
	kind VARCHAR(20) NOT NULL, 
	data BYTEA NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (name)
);

-- Comptes, sécurité et notifications : otp_codes
CREATE TABLE otp_codes (
	id SERIAL NOT NULL, 
	phone VARCHAR(20) NOT NULL, 
	code_hash VARCHAR(128) NOT NULL, 
	expires_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	attempts INTEGER NOT NULL, 
	used BOOLEAN NOT NULL, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_otp_codes_phone ON otp_codes (phone);

-- Pièces et connaissances de diagnostic : part_categories
CREATE TABLE part_categories (
	id SERIAL NOT NULL, 
	slug VARCHAR(80) NOT NULL, 
	parent_id INTEGER, 
	name_fr VARCHAR(120) NOT NULL, 
	name_ar VARCHAR(120), 
	synonyms JSON NOT NULL, 
	pilot BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (slug), 
	FOREIGN KEY(parent_id) REFERENCES part_categories (id)
);
CREATE INDEX ix_part_categories_parent_id ON part_categories (parent_id);

-- Comptes, sécurité et notifications : revoked_tokens
CREATE TABLE revoked_tokens (
	jti VARCHAR(40) NOT NULL, 
	expires_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (jti)
);
CREATE INDEX ix_revoked_tokens_expires_at ON revoked_tokens (expires_at);

-- Comptes, sécurité et notifications : security_events
CREATE TABLE security_events (
	id SERIAL NOT NULL, 
	kind VARCHAR(40) NOT NULL, 
	client_hash VARCHAR(16), 
	user_id INTEGER, 
	detail VARCHAR(300), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_security_events_created_at ON security_events (created_at);
CREATE INDEX ix_security_events_kind ON security_events (kind);

-- Diagnostic, demandes et retours : vehicle_requests
CREATE TABLE vehicle_requests (
	id SERIAL NOT NULL, 
	brand VARCHAR(60) NOT NULL, 
	model VARCHAR(80) NOT NULL, 
	year INTEGER, 
	engine VARCHAR(60), 
	client_hash VARCHAR(16), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);

-- Géographie : wilayas
CREATE TABLE wilayas (
	code VARCHAR(4) NOT NULL, 
	nom_fr VARCHAR(100) NOT NULL, 
	nom_ar VARCHAR(100), 
	active BOOLEAN NOT NULL, 
	lat FLOAT, 
	lng FLOAT, 
	bbox JSON, 
	PRIMARY KEY (code)
);

-- Géographie : communes
CREATE TABLE communes (
	id SERIAL NOT NULL, 
	code VARCHAR(8) NOT NULL, 
	wilaya_code VARCHAR(4) NOT NULL, 
	nom_fr VARCHAR(100) NOT NULL, 
	nom_ar VARCHAR(100), 
	lat FLOAT, 
	lng FLOAT, 
	PRIMARY KEY (id), 
	UNIQUE (code), 
	FOREIGN KEY(wilaya_code) REFERENCES wilayas (code)
);
CREATE INDEX ix_communes_wilaya_code ON communes (wilaya_code);

-- Pièces et connaissances de diagnostic : dtc_parts
CREATE TABLE dtc_parts (
	code VARCHAR(8) NOT NULL, 
	category_id INTEGER NOT NULL, 
	weight FLOAT NOT NULL, 
	PRIMARY KEY (code, category_id), 
	FOREIGN KEY(code) REFERENCES dtc_codes (code) ON DELETE CASCADE, 
	FOREIGN KEY(category_id) REFERENCES part_categories (id)
);

-- Pièces et connaissances de diagnostic : fault_parts
CREATE TABLE fault_parts (
	fault_id INTEGER NOT NULL, 
	category_id INTEGER NOT NULL, 
	weight FLOAT NOT NULL, 
	PRIMARY KEY (fault_id, category_id), 
	FOREIGN KEY(fault_id) REFERENCES faults (id) ON DELETE CASCADE, 
	FOREIGN KEY(category_id) REFERENCES part_categories (id)
);

-- Référentiel des véhicules : models
CREATE TABLE models (
	id SERIAL NOT NULL, 
	brand_id INTEGER NOT NULL, 
	name VARCHAR(80) NOT NULL, 
	pilot BOOLEAN NOT NULL, 
	priority INTEGER DEFAULT '0' NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (brand_id, name), 
	FOREIGN KEY(brand_id) REFERENCES brands (id)
);
CREATE INDEX ix_models_brand_id ON models (brand_id);

-- Magasins et catalogue : search_events
CREATE TABLE search_events (
	id SERIAL NOT NULL, 
	category_id INTEGER NOT NULL, 
	brand_id INTEGER, 
	lat FLOAT, 
	lng FLOAT, 
	offers INTEGER, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(category_id) REFERENCES part_categories (id), 
	FOREIGN KEY(brand_id) REFERENCES brands (id)
);
CREATE INDEX ix_search_events_category_id ON search_events (category_id);
CREATE INDEX ix_search_events_created_at ON search_events (created_at);

-- Comptes, sécurité et notifications : users
CREATE TABLE users (
	id SERIAL NOT NULL, 
	phone VARCHAR(20) NOT NULL, 
	password_hash VARCHAR(200), 
	role VARCHAR(20) NOT NULL, 
	name VARCHAR(120), 
	first_name VARCHAR(60), 
	last_name VARCHAR(60), 
	email VARCHAR(160), 
	commune_id INTEGER, 
	birth_date DATE, 
	lang VARCHAR(5) NOT NULL, 
	consent_at TIMESTAMP WITH TIME ZONE, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	phone_verified_at TIMESTAMP WITH TIME ZONE, 
	token_version INTEGER DEFAULT '0' NOT NULL, 
	totp_secret VARCHAR(300), 
	totp_enabled_at TIMESTAMP WITH TIME ZONE, 
	totp_last_step INTEGER, 
	totp_backup_codes JSON, 
	PRIMARY KEY (id), 
	FOREIGN KEY(commune_id) REFERENCES communes (id)
);
CREATE UNIQUE INDEX ix_users_phone ON users (phone);

-- Référentiel des véhicules : vehicle_variants
CREATE TABLE vehicle_variants (
	id SERIAL NOT NULL, 
	model_id INTEGER NOT NULL, 
	year_from INTEGER NOT NULL, 
	year_to INTEGER, 
	engine VARCHAR(60) NOT NULL, 
	fuel VARCHAR(20) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(model_id) REFERENCES models (id)
);
CREATE INDEX ix_vehicle_variants_model_id ON vehicle_variants (model_id);

-- Comptes, sécurité et notifications : admin_actions
CREATE TABLE admin_actions (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	action VARCHAR(60) NOT NULL, 
	target VARCHAR(120), 
	details JSON, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

-- Diagnostic, demandes et retours : mechanic_jobs
CREATE TABLE mechanic_jobs (
	id SERIAL NOT NULL, 
	mechanic_user_id INTEGER NOT NULL, 
	plate VARCHAR(20), 
	variant_id INTEGER, 
	label VARCHAR(120), 
	client_first_name VARCHAR(60), 
	problem VARCHAR(500), 
	mileage_km INTEGER, 
	status VARCHAR(10) NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	done_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(mechanic_user_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(variant_id) REFERENCES vehicle_variants (id)
);
CREATE INDEX ix_mechanic_jobs_mechanic_user_id ON mechanic_jobs (mechanic_user_id);
CREATE INDEX ix_mechanic_jobs_status ON mechanic_jobs (status);

-- Comptes, sécurité et notifications : notifications_sent
CREATE TABLE notifications_sent (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	key VARCHAR(120) NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_notification_user_key UNIQUE (user_id, key), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_notifications_sent_user_id ON notifications_sent (user_id);

-- Pièces et connaissances de diagnostic : part_references
CREATE TABLE part_references (
	id SERIAL NOT NULL, 
	category_id INTEGER NOT NULL, 
	variant_id INTEGER NOT NULL, 
	oem_ref VARCHAR(60) NOT NULL, 
	part_brand VARCHAR(60), 
	source VARCHAR(40) NOT NULL, 
	verified_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(category_id) REFERENCES part_categories (id), 
	FOREIGN KEY(variant_id) REFERENCES vehicle_variants (id)
);
CREATE INDEX ix_part_references_category_id ON part_references (category_id);
CREATE INDEX ix_part_references_oem_ref ON part_references (oem_ref);
CREATE INDEX ix_part_references_variant_id ON part_references (variant_id);

-- Voitures du client : plate_reports
CREATE TABLE plate_reports (
	id SERIAL NOT NULL, 
	plate VARCHAR(16) NOT NULL, 
	reporter_user_id INTEGER, 
	message TEXT, 
	status VARCHAR(20) NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	resolved_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(reporter_user_id) REFERENCES users (id) ON DELETE SET NULL
);
CREATE INDEX ix_plate_reports_plate ON plate_reports (plate);

-- Voitures du client : price_watches
CREATE TABLE price_watches (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	category_id INTEGER NOT NULL, 
	variant_id INTEGER, 
	reference_price FLOAT, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_price_watch_user_category UNIQUE (user_id, category_id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(category_id) REFERENCES part_categories (id), 
	FOREIGN KEY(variant_id) REFERENCES vehicle_variants (id)
);
CREATE INDEX ix_price_watches_user_id ON price_watches (user_id);

-- Comptes, sécurité et notifications : push_subscriptions
CREATE TABLE push_subscriptions (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	endpoint VARCHAR(600) NOT NULL, 
	p256dh VARCHAR(200) NOT NULL, 
	auth VARCHAR(100) NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	last_ok_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	UNIQUE (endpoint)
);
CREATE INDEX ix_push_subscriptions_user_id ON push_subscriptions (user_id);

-- Magasins et catalogue : shops
CREATE TABLE shops (
	id SERIAL NOT NULL, 
	name VARCHAR(160) NOT NULL, 
	phone VARCHAR(20), 
	whatsapp VARCHAR(20), 
	commune_id INTEGER, 
	lat FLOAT, 
	lng FLOAT, 
	address VARCHAR(255), 
	landmark VARCHAR(200), 
	hours VARCHAR(255), 
	opening JSON, 
	closed_until DATE, 
	closed_note VARCHAR(120), 
	reject_reason VARCHAR(255), 
	shop_type VARCHAR(20) NOT NULL, 
	specialties JSON, 
	parts_origin JSON NOT NULL, 
	sale_mode VARCHAR(20), 
	photo_url VARCHAR(255), 
	status VARCHAR(20) NOT NULL, 
	source VARCHAR(20) NOT NULL, 
	osm_id VARCHAR(40), 
	surveyor VARCHAR(80), 
	visited_at TIMESTAMP WITH TIME ZONE, 
	verified_at TIMESTAMP WITH TIME ZONE, 
	owner_user_id INTEGER, 
	is_demo BOOLEAN NOT NULL, 
	survey JSON, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(commune_id) REFERENCES communes (id), 
	UNIQUE (osm_id), 
	FOREIGN KEY(owner_user_id) REFERENCES users (id)
);
CREATE UNIQUE INDEX ix_shops_phone ON shops (phone);
CREATE INDEX ix_shops_status ON shops (status);

-- Voitures du client : user_vehicles
CREATE TABLE user_vehicles (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	plate VARCHAR(16) NOT NULL, 
	variant_id INTEGER, 
	year INTEGER, 
	label VARCHAR(120), 
	nickname VARCHAR(60), 
	mileage_km INTEGER, 
	vin VARCHAR(17), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	UNIQUE (plate), 
	FOREIGN KEY(variant_id) REFERENCES vehicle_variants (id)
);
CREATE INDEX ix_user_vehicles_user_id ON user_vehicles (user_id);

-- Diagnostic, demandes et retours : diagnosis_sessions
CREATE TABLE diagnosis_sessions (
	id SERIAL NOT NULL, 
	user_id INTEGER, 
	variant_id INTEGER, 
	user_vehicle_id INTEGER, 
	mechanic_job_id INTEGER, 
	input_text TEXT NOT NULL, 
	lang VARCHAR(5) NOT NULL, 
	dtc_codes JSON NOT NULL, 
	answers JSON NOT NULL, 
	warning_lights JSON, 
	engine_sound JSON, 
	result_json JSON, 
	retrieved_chunk_ids JSON NOT NULL, 
	model_version VARCHAR(60) NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	access_token VARCHAR(40), 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(variant_id) REFERENCES vehicle_variants (id), 
	FOREIGN KEY(user_vehicle_id) REFERENCES user_vehicles (id) ON DELETE SET NULL, 
	FOREIGN KEY(mechanic_job_id) REFERENCES mechanic_jobs (id) ON DELETE SET NULL
);
CREATE INDEX ix_diagnosis_sessions_mechanic_job_id ON diagnosis_sessions (mechanic_job_id);

-- Voitures du client : fuel_fills
CREATE TABLE fuel_fills (
	id SERIAL NOT NULL, 
	user_vehicle_id INTEGER NOT NULL, 
	done_on DATE NOT NULL, 
	km INTEGER NOT NULL, 
	liters FLOAT NOT NULL, 
	price FLOAT, 
	"full" BOOLEAN NOT NULL, 
	station VARCHAR(120), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_vehicle_id) REFERENCES user_vehicles (id) ON DELETE CASCADE
);
CREATE INDEX ix_fuel_fills_user_vehicle_id ON fuel_fills (user_vehicle_id);

-- Voitures du client : maintenance_visits
CREATE TABLE maintenance_visits (
	id SERIAL NOT NULL, 
	user_vehicle_id INTEGER NOT NULL, 
	done_on DATE NOT NULL, 
	km INTEGER, 
	price FLOAT, 
	place VARCHAR(120), 
	note VARCHAR(300), 
	shop_id INTEGER, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_vehicle_id) REFERENCES user_vehicles (id) ON DELETE CASCADE, 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE SET NULL
);
CREATE INDEX ix_maintenance_visits_user_vehicle_id ON maintenance_visits (user_vehicle_id);

-- Magasins et catalogue : price_points
CREATE TABLE price_points (
	id SERIAL NOT NULL, 
	product_id INTEGER NOT NULL, 
	shop_id INTEGER NOT NULL, 
	category_id INTEGER NOT NULL, 
	condition VARCHAR(20) NOT NULL, 
	price FLOAT, 
	recorded_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE, 
	FOREIGN KEY(category_id) REFERENCES part_categories (id)
);
CREATE INDEX ix_price_points_category_id ON price_points (category_id);
CREATE INDEX ix_price_points_product_id ON price_points (product_id);
CREATE INDEX ix_price_points_recorded_at ON price_points (recorded_at);
CREATE INDEX ix_price_points_shop_id ON price_points (shop_id);

-- Magasins et catalogue : products
CREATE TABLE products (
	id SERIAL NOT NULL, 
	shop_id INTEGER NOT NULL, 
	category_id INTEGER NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	oem_ref VARCHAR(60), 
	part_brand VARCHAR(60), 
	condition VARCHAR(20) NOT NULL, 
	price FLOAT, 
	in_stock BOOLEAN NOT NULL, 
	photo_url VARCHAR(255), 
	updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	price_confirmed_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE, 
	FOREIGN KEY(category_id) REFERENCES part_categories (id)
);
CREATE INDEX ix_products_category_id ON products (category_id);
CREATE INDEX ix_products_oem_ref ON products (oem_ref);
CREATE INDEX ix_products_shop_id ON products (shop_id);

-- Magasins et catalogue : shop_activity
CREATE TABLE shop_activity (
	id SERIAL NOT NULL, 
	shop_id INTEGER NOT NULL, 
	user_id INTEGER, 
	action VARCHAR(40) NOT NULL, 
	target VARCHAR(200), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE SET NULL
);
CREATE INDEX ix_shop_activity_created_at ON shop_activity (created_at);
CREATE INDEX ix_shop_activity_shop_id ON shop_activity (shop_id);

-- Magasins et catalogue : shop_brands
CREATE TABLE shop_brands (
	shop_id INTEGER NOT NULL, 
	brand_id INTEGER NOT NULL, 
	source VARCHAR(20) NOT NULL, 
	confirmed_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (shop_id, brand_id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE, 
	FOREIGN KEY(brand_id) REFERENCES brands (id)
);

-- Magasins et catalogue : shop_categories
CREATE TABLE shop_categories (
	shop_id INTEGER NOT NULL, 
	category_id INTEGER NOT NULL, 
	source VARCHAR(20) NOT NULL, 
	confidence FLOAT NOT NULL, 
	confirmed_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (shop_id, category_id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE, 
	FOREIGN KEY(category_id) REFERENCES part_categories (id)
);

-- Magasins et catalogue : shop_claims
CREATE TABLE shop_claims (
	id SERIAL NOT NULL, 
	shop_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	reason VARCHAR(255), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	resolved_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_shop_claims_shop_id ON shop_claims (shop_id);

-- Magasins et catalogue : shop_events
CREATE TABLE shop_events (
	id SERIAL NOT NULL, 
	shop_id INTEGER NOT NULL, 
	kind VARCHAR(20) NOT NULL, 
	client_hash VARCHAR(16), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE
);
CREATE INDEX ix_shop_events_created_at ON shop_events (created_at);
CREATE INDEX ix_shop_events_shop_id ON shop_events (shop_id);

-- Magasins et catalogue : shop_members
CREATE TABLE shop_members (
	id SERIAL NOT NULL, 
	shop_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	permissions JSON NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	added_by INTEGER, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_shop_members UNIQUE (shop_id, user_id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(added_by) REFERENCES users (id) ON DELETE SET NULL
);
CREATE INDEX ix_shop_members_shop_id ON shop_members (shop_id);
CREATE INDEX ix_shop_members_user_id ON shop_members (user_id);

-- Magasins et catalogue : shop_ratings
CREATE TABLE shop_ratings (
	id SERIAL NOT NULL, 
	shop_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	stars INTEGER NOT NULL, 
	welcome INTEGER, 
	comment TEXT, 
	verified BOOLEAN NOT NULL, 
	reply TEXT, 
	reply_at TIMESTAMP WITH TIME ZONE, 
	reported_at TIMESTAMP WITH TIME ZONE, 
	report_reason VARCHAR(300), 
	hidden_at TIMESTAMP WITH TIME ZONE, 
	hidden_reason VARCHAR(300), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_shop_rating_user UNIQUE (shop_id, user_id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_shop_ratings_shop_id ON shop_ratings (shop_id);
CREATE INDEX ix_shop_ratings_user_id ON shop_ratings (user_id);

-- Voitures du client : vehicle_documents
CREATE TABLE vehicle_documents (
	id SERIAL NOT NULL, 
	user_vehicle_id INTEGER NOT NULL, 
	kind VARCHAR(20) NOT NULL, 
	done_on DATE, 
	valid_until DATE NOT NULL, 
	provider VARCHAR(120), 
	price FLOAT, 
	note VARCHAR(300), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_vehicle_id) REFERENCES user_vehicles (id) ON DELETE CASCADE
);
CREATE INDEX ix_vehicle_documents_user_vehicle_id ON vehicle_documents (user_vehicle_id);

-- Voitures du client : vehicle_sound_checks
CREATE TABLE vehicle_sound_checks (
	id SERIAL NOT NULL, 
	user_vehicle_id INTEGER NOT NULL, 
	state VARCHAR(12) NOT NULL, 
	score FLOAT NOT NULL, 
	verdict VARCHAR(16) NOT NULL, 
	details JSON NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_vehicle_id) REFERENCES user_vehicles (id) ON DELETE CASCADE
);
CREATE INDEX ix_vehicle_sound_checks_user_vehicle_id ON vehicle_sound_checks (user_vehicle_id);

-- Voitures du client : vehicle_sound_profiles
CREATE TABLE vehicle_sound_profiles (
	id SERIAL NOT NULL, 
	user_vehicle_id INTEGER NOT NULL, 
	state VARCHAR(12) NOT NULL, 
	takes JSON NOT NULL, 
	profile JSON, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_sound_profile_vehicle_state UNIQUE (user_vehicle_id, state), 
	FOREIGN KEY(user_vehicle_id) REFERENCES user_vehicles (id) ON DELETE CASCADE
);
CREATE INDEX ix_vehicle_sound_profiles_user_vehicle_id ON vehicle_sound_profiles (user_vehicle_id);

-- Voitures du client : vehicle_transfers
CREATE TABLE vehicle_transfers (
	id SERIAL NOT NULL, 
	user_vehicle_id INTEGER NOT NULL, 
	from_user_id INTEGER, 
	code_hash VARCHAR(64) NOT NULL, 
	include_prices BOOLEAN NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	expires_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	accepted_by INTEGER, 
	accepted_at TIMESTAMP WITH TIME ZONE, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_vehicle_id) REFERENCES user_vehicles (id) ON DELETE CASCADE, 
	FOREIGN KEY(from_user_id) REFERENCES users (id) ON DELETE SET NULL, 
	FOREIGN KEY(accepted_by) REFERENCES users (id) ON DELETE SET NULL
);
CREATE INDEX ix_vehicle_transfers_code_hash ON vehicle_transfers (code_hash);
CREATE INDEX ix_vehicle_transfers_user_vehicle_id ON vehicle_transfers (user_vehicle_id);

-- Diagnostic, demandes et retours : contact_events
CREATE TABLE contact_events (
	id SERIAL NOT NULL, 
	session_id INTEGER, 
	shop_id INTEGER NOT NULL, 
	category_id INTEGER, 
	variant_id INTEGER, 
	channel VARCHAR(20) NOT NULL, 
	client_hash VARCHAR(16), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(session_id) REFERENCES diagnosis_sessions (id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE, 
	FOREIGN KEY(category_id) REFERENCES part_categories (id), 
	FOREIGN KEY(variant_id) REFERENCES vehicle_variants (id)
);
CREATE INDEX ix_contact_events_client_hash ON contact_events (client_hash);
CREATE INDEX ix_contact_events_shop_id ON contact_events (shop_id);

-- Diagnostic, demandes et retours : feedback
CREATE TABLE feedback (
	id SERIAL NOT NULL, 
	session_id INTEGER, 
	shop_id INTEGER, 
	category_id INTEGER, 
	part_found BOOLEAN, 
	diagnosis_correct BOOLEAN, 
	comment TEXT, 
	client_hash VARCHAR(16), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(session_id) REFERENCES diagnosis_sessions (id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE, 
	FOREIGN KEY(category_id) REFERENCES part_categories (id)
);
CREATE INDEX ix_feedback_client_hash ON feedback (client_hash);
CREATE INDEX ix_feedback_shop_id ON feedback (shop_id);

-- Voitures du client : maintenance_records
CREATE TABLE maintenance_records (
	id SERIAL NOT NULL, 
	user_vehicle_id INTEGER NOT NULL, 
	visit_id INTEGER, 
	item VARCHAR(40) NOT NULL, 
	label VARCHAR(80), 
	km INTEGER, 
	done_on DATE NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_vehicle_id) REFERENCES user_vehicles (id) ON DELETE CASCADE, 
	FOREIGN KEY(visit_id) REFERENCES maintenance_visits (id) ON DELETE CASCADE
);
CREATE INDEX ix_maintenance_records_user_vehicle_id ON maintenance_records (user_vehicle_id);
CREATE INDEX ix_maintenance_records_visit_id ON maintenance_records (visit_id);

-- Magasins et catalogue : part_holds
CREATE TABLE part_holds (
	id SERIAL NOT NULL, 
	shop_id INTEGER NOT NULL, 
	product_id INTEGER, 
	user_id INTEGER NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	price FLOAT, 
	code VARCHAR(4) NOT NULL, 
	until TIMESTAMP WITH TIME ZONE NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	answered_at TIMESTAMP WITH TIME ZONE, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE, 
	FOREIGN KEY(product_id) REFERENCES products (id) ON DELETE SET NULL, 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_part_holds_shop_id ON part_holds (shop_id);
CREATE INDEX ix_part_holds_status ON part_holds (status);
CREATE INDEX ix_part_holds_user_id ON part_holds (user_id);

-- Diagnostic, demandes et retours : part_requests
CREATE TABLE part_requests (
	id SERIAL NOT NULL, 
	session_id INTEGER, 
	user_id INTEGER, 
	variant_id INTEGER, 
	category_id INTEGER NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	mechanic_job_id INTEGER, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	token VARCHAR(32), 
	seen_at TIMESTAMP WITH TIME ZONE, 
	photo_url VARCHAR(255), 
	PRIMARY KEY (id), 
	FOREIGN KEY(session_id) REFERENCES diagnosis_sessions (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(variant_id) REFERENCES vehicle_variants (id), 
	FOREIGN KEY(category_id) REFERENCES part_categories (id), 
	FOREIGN KEY(mechanic_job_id) REFERENCES mechanic_jobs (id) ON DELETE SET NULL
);
CREATE INDEX ix_part_requests_mechanic_job_id ON part_requests (mechanic_job_id);

-- Magasins et catalogue : product_fitments
CREATE TABLE product_fitments (
	product_id INTEGER NOT NULL, 
	variant_id INTEGER NOT NULL, 
	PRIMARY KEY (product_id, variant_id), 
	FOREIGN KEY(product_id) REFERENCES products (id) ON DELETE CASCADE, 
	FOREIGN KEY(variant_id) REFERENCES vehicle_variants (id)
);

-- Diagnostic, demandes et retours : second_opinions
CREATE TABLE second_opinions (
	id SERIAL NOT NULL, 
	session_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	wilaya_code VARCHAR(4), 
	question VARCHAR(300), 
	status VARCHAR(10) NOT NULL, 
	mechanic_user_id INTEGER, 
	verdict VARCHAR(10), 
	fault_id INTEGER, 
	category_id INTEGER, 
	note VARCHAR(500), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	answered_at TIMESTAMP WITH TIME ZONE, 
	seen_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id), 
	UNIQUE (session_id), 
	FOREIGN KEY(session_id) REFERENCES diagnosis_sessions (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(wilaya_code) REFERENCES wilayas (code), 
	FOREIGN KEY(mechanic_user_id) REFERENCES users (id) ON DELETE SET NULL, 
	FOREIGN KEY(fault_id) REFERENCES faults (id), 
	FOREIGN KEY(category_id) REFERENCES part_categories (id)
);
CREATE INDEX ix_second_opinions_mechanic_user_id ON second_opinions (mechanic_user_id);
CREATE INDEX ix_second_opinions_status ON second_opinions (status);
CREATE INDEX ix_second_opinions_user_id ON second_opinions (user_id);
CREATE INDEX ix_second_opinions_wilaya_code ON second_opinions (wilaya_code);

-- Diagnostic, demandes et retours : request_responses
CREATE TABLE request_responses (
	request_id INTEGER NOT NULL, 
	shop_id INTEGER NOT NULL, 
	available BOOLEAN, 
	price FLOAT, 
	notified_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	responded_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (request_id, shop_id), 
	FOREIGN KEY(request_id) REFERENCES part_requests (id) ON DELETE CASCADE, 
	FOREIGN KEY(shop_id) REFERENCES shops (id) ON DELETE CASCADE
);

-- Position des magasins : colonne PostGIS calculée depuis lat/lng, indexée pour les recherches de proximité
ALTER TABLE shops ADD COLUMN geom geography(Point, 4326) GENERATED ALWAYS AS (
  CASE WHEN lat IS NULL OR lng IS NULL THEN NULL
  ELSE ST_SetSRID(ST_MakePoint(lng, lat), 4326)::geography END) STORED;
CREATE INDEX ix_shops_geom ON shops USING GIST (geom);
