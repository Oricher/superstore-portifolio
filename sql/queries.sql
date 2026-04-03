-- ⚠️  NOTA SOBRE OS RESULTADOS ABAIXO
-- Os resultados comentados originalmente estavam ERRADOS.
-- Causa: a conversão stage → raw usava REPLACE(sales, '.', '') que
-- remove o ponto decimal (ex: 261.96 → 26196, erro de 100×).
-- A correção é usar CAST(sales AS DECIMAL(10,4)) na inserção.
-- Os resultados corretos foram verificados diretamente no CSV (Python).

-- Total de lucro por categoria
SELECT Category, SUM(Profit) AS TotalProfit
FROM superstore_raw
GROUP BY Category
ORDER BY TotalProfit DESC;

/*-- Resultado correto (após fix do CAST):
Technology      145.454,95
Office Supplies 122.490,80
Furniture        18.451,27
*/

-- Total de lucro por subcategoria
SELECT Sub_Category, SUM(Profit) AS TotalProfit
FROM superstore_raw
GROUP BY Sub_Category
ORDER BY TotalProfit DESC;

/*-- Resultado correto (após fix do CAST):
Copiers       55.617,82
Phones        44.515,73
Accessories   41.936,64
Paper         34.053,57
Binders       30.221,76
Storage       21.278,83
Chairs        26.590,17
Appliances    18.138,01
Furnishings   13.059,14
Envelopes      6.964,18
Labels         5.546,25
Art            6.527,79
Machines       3.384,76
Fasteners        949,52
Supplies      -1.189,10
Bookcases     -3.472,56
Tables       -17.725,48

-- Observação: Tables, Bookcases e Supplies apresentam prejuízo.
-- Possível problema de custo, desconto excessivo ou logística.
*/

-- Maiores prejuízos por subcategoria
SELECT Sub_Category,
       SUM(Profit) AS TotalProfit
FROM superstore_raw
GROUP BY Sub_Category
HAVING SUM(Profit) < 0
ORDER BY TotalProfit;
/*-- Resultado correto (após fix do CAST):
Tables       -17.725,48
Bookcases     -3.472,56
Supplies      -1.189,10
-- possível problema de custo, desconto ou logística.
*/

-- Margem de lucro por categoria
SELECT Category,
       SUM(Profit) AS TotalProfit,
       SUM(Sales) AS TotalSales,
       ROUND((SUM(Profit) / SUM(Sales)) * 100, 2) AS ProfitMarginPercentage
FROM superstore_raw
GROUP BY Category
ORDER BY ProfitMarginPercentage DESC;
/*-- Resultado correto (após fix do CAST):
Technology      145.454,95   827.455,87   17,58%
Office Supplies 122.490,80   705.422,33   17,36%
Furniture        18.451,27   741.999,80    2,49%