# Dataset format
Required CSV columns: `date`, `temp_c`, `humidity_pct`, `wind_kmh`, `precip_mm`. Optional location column: `city`.
Aliases are accepted by the validator (for example `temperature`, `humidity`, `wind_speed`, `precipitation`). Blank numeric cells are imputed using the mean of valid values in that column. Rows with missing/invalid dates, unparsable numeric values, or values outside documented physical bounds are excluded. The single normalized `validated_weather.csv` file is passed unchanged to every Java/C executable.
