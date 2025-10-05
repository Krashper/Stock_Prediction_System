from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook

from sqlalchemy.orm import Session
from typing import Dict
from tasks.utils import get_security_types, get_securities
from sqlalchemy import create_engine
import asyncio


def load_data(
    function,
    url: str,
    params: Dict[str, str] = {},
    *args
) -> None:
    if params:
        results = asyncio.run(function(url, params, *args))
    else:
        results = asyncio.run(function(url, *args))
    
    url = "url"
    engine = create_engine(url)
    session = Session(engine)

    session.add_all(results)
    session.commit()


# load_data("https://iss.moex.com/iss/engines/stock/markets.json", get_security_types)
params = {
    "engine": "stock"
}
load_data(get_securities, "https://iss.moex.com/iss/securities.json", params, "shares")
