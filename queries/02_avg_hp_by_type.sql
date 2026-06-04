-- Query 2: Average HP by Pokémon Type
-- Uses the unpivoted type table so secondary types are included.

SELECT
  pokemon_type,
  ROUND(AVG(HP), 2) AS avg_hp,
  COUNT(*) AS pokemon_count
FROM `YOUR_PROJECT_ID.pokemon_analysis.pokemon_by_type`
GROUP BY pokemon_type
ORDER BY avg_hp DESC;
