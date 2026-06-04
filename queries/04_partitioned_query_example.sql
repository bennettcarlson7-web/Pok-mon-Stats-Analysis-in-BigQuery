-- Query 4: Partitioned Query Example
-- Filters on the partition column (Generation) and cluster column (pokemon_type)
-- for efficient partition/cluster pruning on pokemon_by_type.

SELECT
  Name,
  pokemon_type,
  Attack,
  HP,
  Generation,
  Legendary
FROM `YOUR_PROJECT_ID.pokemon_analysis.pokemon_by_type`
WHERE Generation = 1
  AND pokemon_type = 'Fire'
ORDER BY Attack DESC;
