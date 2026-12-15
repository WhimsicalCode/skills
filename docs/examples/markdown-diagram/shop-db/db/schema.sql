-- Acme Shop's database (fictional).
create table customers (
  id bigserial primary key,
  email text not null unique,
  name text not null,
  created_at timestamptz not null default now()
);
create table addresses (
  id bigserial primary key,
  customer_id bigint not null references customers(id),
  line1 text not null,
  city text not null,
  country char(2) not null
);
create table products (
  id bigserial primary key,
  sku text not null unique,
  name text not null,
  price_cents integer not null
);
create table orders (
  id bigserial primary key,
  customer_id bigint not null references customers(id),
  shipping_address_id bigint references addresses(id),
  status text not null check (status in ('pending', 'paid', 'shipped', 'cancelled')),
  created_at timestamptz not null default now()
);
create table order_items (
  order_id bigint not null references orders(id),
  product_id bigint not null references products(id),
  quantity integer not null check (quantity > 0),
  price_cents integer not null,
  primary key (order_id, product_id)
);
create table payments (
  id bigserial primary key,
  order_id bigint not null unique references orders(id),
  provider_ref text not null,
  amount_cents integer not null,
  paid_at timestamptz
);
