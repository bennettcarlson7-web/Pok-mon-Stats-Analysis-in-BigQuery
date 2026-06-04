-- Query 3: Legendary Pokémon Count by Generation

SELECT
  Generation,
  COUNTIF(Legendary) AS legendary_count,
  COUNT(*) AS total_pokemon,
  ROUND(COUNTIF(Legendary) / COUNT(*) * 100, 2) AS legendary_pct
FROM `YOUR_PROJECT_ID.pokemon_analysis.pokemon`
GROUP BY Generation
ORDER BY Generation;
