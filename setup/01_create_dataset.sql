-- Step 2: Create a BigQuery dataset
-- Replace YOUR_PROJECT_ID before running, or use the Python automation script.

CREATE SCHEMA IF NOT EXISTS `YOUR_PROJECT_ID.pokemon_analysis`
OPTIONS (
  description = 'Pokemon stats analysis dataset',
  location = 'US'
);
