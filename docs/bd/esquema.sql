-- Esquema de la base de datos · Farmacias Aduviri S.A.
-- Generado desde instance/farmacia.db (SQLite).
-- Sirve para dbdiagram.io, drawSQL, MySQL Workbench, DBeaver, etc.

PRAGMA foreign_keys = ON;

CREATE TABLE banners (
	id INTEGER NOT NULL, 
	title VARCHAR(140) NOT NULL, 
	subtitle VARCHAR(240), 
	image_url VARCHAR(500), 
	link_url VARCHAR(300), 
	cta_label VARCHAR(60), 
	sort_order INTEGER NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id)
);
CREATE TABLE branches (
	id INTEGER NOT NULL, 
	name VARCHAR(120) NOT NULL, 
	address VARCHAR(220) NOT NULL, 
	phone VARCHAR(30), 
	schedule VARCHAR(140), 
	manager_name VARCHAR(120), 
	notes VARCHAR(220), 
	sort_order INTEGER NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id)
);
CREATE TABLE categories (
	id INTEGER NOT NULL, 
	name VARCHAR(80) NOT NULL, 
	slug VARCHAR(90) NOT NULL, 
	description VARCHAR(220), 
	icon VARCHAR(40) NOT NULL, 
	sort_order INTEGER NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id)
);
CREATE TABLE coupons (
	id INTEGER NOT NULL, 
	code VARCHAR(40) NOT NULL, 
	description VARCHAR(220), 
	discount_type VARCHAR(20) NOT NULL, 
	value NUMERIC(10, 2) NOT NULL, 
	min_purchase NUMERIC(10, 2) NOT NULL, 
	valid_from DATE, 
	valid_until DATE, 
	max_uses INTEGER, 
	used_count INTEGER NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id)
);
CREATE TABLE order_items (
	id INTEGER NOT NULL, 
	order_id INTEGER NOT NULL, 
	product_id INTEGER, 
	product_name VARCHAR(160) NOT NULL, 
	sku VARCHAR(30) NOT NULL, 
	presentation VARCHAR(100), 
	unit_price NUMERIC(10, 2) NOT NULL, 
	quantity INTEGER NOT NULL, 
	subtotal NUMERIC(10, 2) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(product_id) REFERENCES products (id)
);
CREATE TABLE orders (
	id INTEGER NOT NULL, 
	code VARCHAR(30) NOT NULL, 
	user_id INTEGER NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	subtotal NUMERIC(10, 2) NOT NULL, 
	delivery_fee NUMERIC(10, 2) NOT NULL, 
	total NUMERIC(10, 2) NOT NULL, 
	payment_method VARCHAR(30) NOT NULL, 
	delivery_address VARCHAR(240) NOT NULL, 
	delivery_city VARCHAR(80) NOT NULL, 
	delivery_reference VARCHAR(220), 
	contact_phone VARCHAR(30) NOT NULL, 
	notes TEXT, 
	prescription_confirmed BOOLEAN NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
CREATE TABLE products (
	id INTEGER NOT NULL, 
	sku VARCHAR(30) NOT NULL, 
	name VARCHAR(160) NOT NULL, 
	slug VARCHAR(180) NOT NULL, 
	description TEXT, 
	category_id INTEGER NOT NULL, 
	laboratory VARCHAR(100), 
	presentation VARCHAR(100), 
	price NUMERIC(10, 2) NOT NULL, 
	compare_at_price NUMERIC(10, 2), 
	stock INTEGER NOT NULL, 
	min_stock INTEGER NOT NULL, 
	expiry_date DATE, 
	requires_prescription BOOLEAN NOT NULL, 
	is_featured BOOLEAN NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, supplier_id INTEGER, image_url VARCHAR(500), 
	PRIMARY KEY (id), 
	FOREIGN KEY(category_id) REFERENCES categories (id)
);
CREATE TABLE reviews (
	id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	user_id INTEGER, 
	author_name VARCHAR(120) NOT NULL, 
	rating INTEGER NOT NULL, 
	comment TEXT, 
	is_visible BOOLEAN NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(product_id) REFERENCES products (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
CREATE TABLE stock_movements (
	id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	user_id INTEGER, 
	quantity_change INTEGER NOT NULL, 
	reason VARCHAR(80) NOT NULL, 
	note VARCHAR(220), 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(product_id) REFERENCES products (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
CREATE TABLE suppliers (
	id INTEGER NOT NULL, 
	name VARCHAR(120) NOT NULL, 
	contact_name VARCHAR(120), 
	phone VARCHAR(30), 
	email VARCHAR(160), 
	address VARCHAR(220), 
	notes TEXT, 
	is_active BOOLEAN NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id)
);
CREATE TABLE users (
	id INTEGER NOT NULL, 
	full_name VARCHAR(120) NOT NULL, 
	email VARCHAR(160) NOT NULL, 
	phone VARCHAR(30), 
	address VARCHAR(220), 
	password_hash VARCHAR(255) NOT NULL, 
	role VARCHAR(20) NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	last_login_at DATETIME, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id)
);
CREATE UNIQUE INDEX ix_categories_slug ON categories (slug);
CREATE UNIQUE INDEX ix_users_email ON users (email);
CREATE UNIQUE INDEX ix_orders_code ON orders (code);
CREATE INDEX ix_orders_user_id ON orders (user_id);
CREATE INDEX ix_products_name ON products (name);
CREATE UNIQUE INDEX ix_products_sku ON products (sku);
CREATE UNIQUE INDEX ix_products_slug ON products (slug);
CREATE INDEX ix_order_items_order_id ON order_items (order_id);
CREATE INDEX ix_stock_movements_created_at ON stock_movements (created_at);
CREATE INDEX ix_stock_movements_product_id ON stock_movements (product_id);
CREATE UNIQUE INDEX ix_coupons_code ON coupons (code);
CREATE INDEX ix_suppliers_name ON suppliers (name);
CREATE INDEX ix_reviews_product_id ON reviews (product_id);
CREATE INDEX ix_products_supplier_id ON products (supplier_id);
