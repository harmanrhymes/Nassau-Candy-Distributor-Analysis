-- Creates the view `tx` over the validated dataset produced by `python -m src.pipeline`.
-- {VALIDATED_PATH} is substituted by src/sql_runner.py with the absolute file path.
CREATE OR REPLACE VIEW tx AS
SELECT * FROM read_csv_auto('{VALIDATED_PATH}', header = true,
                            types = {'postal_code': 'VARCHAR', 'postal_code_clean': 'VARCHAR',
                                     'customer_id': 'VARCHAR'});
CREATE OR REPLACE TABLE factories AS SELECT * FROM read_csv_auto('{FACTORIES_PATH}', header = true);
CREATE OR REPLACE TABLE product_factory AS SELECT * FROM read_csv_auto('{MAPPING_PATH}', header = true);
