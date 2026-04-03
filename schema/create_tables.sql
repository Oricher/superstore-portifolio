-- ============================================================
-- SUPERSTORE — Schema de tabelas (3 camadas: stage → raw → clean)
-- ============================================================


-- ── 1. STAGE ─────────────────────────────────────────────────
-- Recebe os dados brutos do CSV sem conversão de tipos.
-- Todos os campos VARCHAR para evitar falhas na importação.

CREATE TABLE IF NOT EXISTS superstore_stage (
    row_id       VARCHAR(50),
    order_id     VARCHAR(50),
    order_date   VARCHAR(50),
    ship_date    VARCHAR(50),
    ship_mode    VARCHAR(50),
    customer_id  VARCHAR(50),
    customer_name VARCHAR(100),
    segment      VARCHAR(50),
    country      VARCHAR(50),
    city         VARCHAR(50),
    state        VARCHAR(50),
    postal_code  VARCHAR(50),
    region       VARCHAR(50),
    product_id   VARCHAR(50),
    category     VARCHAR(50),
    sub_category VARCHAR(50),
    product_name VARCHAR(255),
    sales        VARCHAR(50),
    quantity     VARCHAR(50),
    discount     VARCHAR(50),
    profit       VARCHAR(50)
);


-- ── 2. RAW ───────────────────────────────────────────────────
-- Tipos corretos aplicados. Datas convertidas (formato híbrido).
-- Números convertidos com CAST direto (sem REPLACE — ver nota abaixo).

CREATE TABLE IF NOT EXISTS superstore_raw (
    row_id       INT,
    order_id     VARCHAR(50),
    order_date   DATE,
    ship_date    DATE,
    ship_mode    VARCHAR(50),
    customer_id  VARCHAR(50),
    customer_name VARCHAR(100),
    segment      VARCHAR(50),
    country      VARCHAR(50),
    city         VARCHAR(50),
    state        VARCHAR(50),
    postal_code  INT,
    region       VARCHAR(50),
    product_id   VARCHAR(50),
    category     VARCHAR(50),
    sub_category VARCHAR(50),
    product_name VARCHAR(255),
    sales        DECIMAL(10, 4),
    quantity     INT,
    discount     DECIMAL(5, 4),
    profit       DECIMAL(10, 4)
);

-- NOTA: A conversão numérica deve usar CAST(sales AS DECIMAL(10,4))
-- e NÃO REPLACE(sales, '.', '') — o ponto é separador decimal,
-- não de milhar. Usar REPLACE remove o decimal e multiplica por 100.
-- Exemplo incorreto: REPLACE('261.96', '.', '') → 26196
-- Exemplo correto:   CAST('261.96' AS DECIMAL(10,4)) → 261.96


-- ── 3. CLEAN ─────────────────────────────────────────────────
-- Dados confiáveis: sem duplicatas, textos padronizados,
-- regras de negócio aplicadas, valores validados.

CREATE TABLE IF NOT EXISTS superstore_clean (
    row_id        INT             PRIMARY KEY,
    order_id      VARCHAR(50)     NOT NULL,
    order_date    DATE            NOT NULL,
    ship_date     DATE            NOT NULL,
    ship_mode     VARCHAR(50)     NOT NULL,
    customer_id   VARCHAR(50)     NOT NULL,
    customer_name VARCHAR(100)    NOT NULL,
    segment       ENUM('Consumer', 'Corporate', 'Home Office') NOT NULL,
    country       VARCHAR(50)     NOT NULL,
    city          VARCHAR(50)     NOT NULL,
    state         VARCHAR(50)     NOT NULL,
    postal_code   INT             NOT NULL,
    region        ENUM('East', 'West', 'Central', 'South') NOT NULL,
    product_id    VARCHAR(50)     NOT NULL,
    category      ENUM('Furniture', 'Office Supplies', 'Technology') NOT NULL,
    sub_category  VARCHAR(50)     NOT NULL,
    product_name  VARCHAR(255)    NOT NULL,
    sales         DECIMAL(10, 4)  NOT NULL CHECK (sales > 0),
    quantity      INT             NOT NULL CHECK (quantity > 0),
    discount      DECIMAL(5, 4)   NOT NULL CHECK (discount BETWEEN 0 AND 1),
    profit        DECIMAL(10, 4)  NOT NULL,
    -- colunas derivadas
    days_to_ship  INT             GENERATED ALWAYS AS (DATEDIFF(ship_date, order_date)) STORED,
    profit_margin DECIMAL(8, 4)   GENERATED ALWAYS AS (profit / sales * 100) STORED
);
