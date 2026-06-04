-- Query 1: Top 10 Strongest Pokémon by Attack

SELECT
  Name,
  `Type 1` AS primary_type,
  `Type 2` AS secondary_type,
  Attack,
  HP,
  Total,
  Legendary
FROM `YOUR_PROJECT_ID.pokemon_analysis.pokemon`
ORDER BY Attack DESC
LIMIT 10;
