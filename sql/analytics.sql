-- Execute against output/immigration.db

-- Monthly arrival trend
SELECT arrival_year, arrival_month, SUM(arrival_count) AS total_arrivals
FROM immigration_arrivals
GROUP BY arrival_year, arrival_month
ORDER BY arrival_year, arrival_month;

-- Arrivals by origin country
SELECT origin_country, SUM(arrival_count) AS total_arrivals
FROM immigration_arrivals
GROUP BY origin_country
ORDER BY total_arrivals DESC;

-- Visa category mix
SELECT visa_category, SUM(arrival_count) AS total_arrivals
FROM immigration_arrivals
GROUP BY visa_category
ORDER BY total_arrivals DESC;

-- Origin-to-destination flows
SELECT origin_country, destination_country, SUM(arrival_count) AS total_arrivals
FROM immigration_arrivals
GROUP BY origin_country, destination_country
ORDER BY total_arrivals DESC;
