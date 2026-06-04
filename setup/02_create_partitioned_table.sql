-- Step 4 setup: Create a table partitioned by Generation and clustered by type.
-- Unpivots Type 1 and Type 2 so each Pokemon appears once per type it has.

CREATE OR REPLACE TABLE `YOUR_PROJECT_ID.pokemon_analysis.pokemon_by_type`
PARTITION BY RANGE_BUCKET(
  Generation,
  GENERATE_ARRAY(1, 7, 1)
)
CLUSTER BY pokemon_type
AS
SELECT
  `#` AS pokedex_number,
  Name,
  pokemon_type,
  HP,
  Attack,
  Defense,
  `Sp. Atk` AS sp_atk,
  `Sp. Def` AS sp_def,
  Speed,
  Total,
  Generation,
  Legendary
FROM `YOUR_PROJECT_ID.pokemon_analysis.pokemon`,
UNNEST([`Type 1`, `Type 2`]) AS pokemon_type
WHERE pokemon_type IS NOT NULL;
