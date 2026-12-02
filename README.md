# Astronaut Frequency Dashboard

An interactive Dash application for exploring astronaut selection cohorts and international spaceflight profiles.

## Run locally

```bash
python3 -m pip install -r requirements.txt
python3 dash_gapminder.py
```

Open [http://127.0.0.1:8050](http://127.0.0.1:8050).

## Dashboard features

- Filter astronaut selection records by status and gender.
- View astronaut or flight frequencies by year or decade, with a linear-trend prediction for 2030.
- Explore country-level flight time and flight counts with circular flag bubbles sized by astronaut count.
- Hover or keyboard-focus a country in the list to isolate its bubble.

## Data sources

- [`astronauts.csv`](./astronauts.csv) is an exact copy of NASA's **NASA Astronauts, 1959–Present** dataset on Kaggle. Kaggle lists the dataset as **CC0: Public Domain**: [dataset page](https://www.kaggle.com/datasets/nasa/astronaut-yearbook).
- [`International Astronaut Database.csv`](./International%20Astronaut%20Database.csv) is from the **International Astronaut Dataset (1961–2021)** on Kaggle. Kaggle lists its license as **U.S. Government Works**: [dataset page](https://www.kaggle.com/datasets/kazushiadachi/international-astronaut-dataset-19612021).
- Country flag artwork is served from the local assets in [`assets/flags/`](./assets/flags/). The circular badge SVGs are generated from those local flag images; historical flags for former countries are included as SVG artwork.
