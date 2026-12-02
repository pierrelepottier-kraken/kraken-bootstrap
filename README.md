# Stations Python

Le job lit le CSV des vélos en libre-service, retire les stations sans capacité, calcule leur taux de remplissage et les classe en `empty`, `ok` ou `full`. Le CSV du lab donne **sept stations** dans `stations.parquet`.

## Lancer sur le Mac

Depuis ce dépôt, utilise Python 3.12 et `just` (`brew install just` sur macOS).

```sh
make install PYTHON=python3.12
make ci run
```

`make ci` lance Ruff et pytest. Le rapport est dans `reports/junit.xml`. Le run local lit `data/stations.csv` et crée `output/stations.parquet`. Tu peux changer la source avec `SOURCE_URL` et le dossier avec `OUTPUT_DIR`. [Colonnes du CSV](data/stations.csv) · [Commandes supplémentaires](Makefile)

## Retrouver le résultat dans Airflow

Le manifeste planifie les deux DAG à **6 h UTC**. Dans Docker Desktop, ouvre le volume de l’environnement puis **Data → stations.parquet**.

| DAG | Volume Docker |
|---|---|
| `stations-python-dev` | `kraken-stations-python-dev-output` |
| `stations-python-prod` | `kraken-stations-python-output-prod` |

La CI déploie dev sur `main`. Une approbation dans Actions promeut la même image en prod. [Déployer, lire le Parquet et faire un rollback](https://github.com/pierrelepottier-kraken/kraken/blob/main/docs/deployer-stations.md)
