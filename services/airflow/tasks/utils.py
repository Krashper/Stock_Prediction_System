import requests
from tqdm import tqdm
from multiprocess import Pool
import json
import os

from typing import Dict, Optional, List, Union, Any

from entities import Security_Type, Security, Daily_Quote, \
    Stock_Daily_Metric, Bond_Daily_Metric

from sqlalchemy import create_engine
from sqlalchemy.orm import Session


def get_data_by_url(url: str, params: Optional[Dict[str, str]] = {}) -> dict:
    """
    Получает данные по URL и возвращает в JSON-формате.
    
    Parameters:
    url: str
        URL-адрес для выполнения GET запроса
    params: Optional[Dict[str, str]]
        Параметры запроса (опционально)
    
    Returns:
    Данные в JSON-формате
    """
    response = requests.get(url, params=params)
    cleaned_text = response.text.replace("\t", "")
    data = json.loads(cleaned_text)

    return data


def get_security_types(
    url: str
) -> List[Security_Type]:
    """
    Создает и возвращает список объектов Security_Type.
    
    Parameters:
    url: str
        URL-адрес для получения данных о типах ценных бумаг
    
    Returns:
    Список объектов Security_Type
    """
    json_data = get_data_by_url(url)
    columns = json_data["markets"]["columns"]
    data = json_data["markets"]["data"]

    name_idx = columns.index("NAME")
    description_idx = columns.index("title")

    security_types = [Security_Type(
        name=row[name_idx],
        description=row[description_idx]
    ) for row in data]
    
    return security_types


def get_security_type_id(security_type: str) -> int:
    """
    Возвращает id типа ценной бумаги по её названию

    Parameters:
    security_type: str
        Название типа ценной бумаги

    Returns:
    Id типа ценной бумаги
    """
    try:
        engine = create_engine("postgresql+psycopg2://postgres:86754231qaZ@localhost:5434/Stocks_MOEX")
        session = Session(engine)

        security_type_id = session.query(Security_Type.id).filter_by(name=security_type).first()[0]

        return security_type_id
    except:
        return None


def get_securities(
    url: str,
    params: Dict[str, str],
    security_type: str
) -> List[Security]:
    """
    Создает и возвращает список объектов Security.
    
    Parameters:
    url: str
        URL-адрес для получения данных о ценных бумагах
    params: Dict[str, str]
        Параметры GET-запроса
    security_type: str
        Тип ценной бумаги
    
    Returns:
    Список объектов Security
    """
    params["market"] = security_type
    json_data = get_data_by_url(url, params)
    columns = json_data["securities"]["columns"]
    data = json_data["securities"]["data"]

    secid_idx = columns.index("secid")
    shortname_idx = columns.index("shortname")
    regnumber_idx = columns.index("regnumber")
    name_idx = columns.index("name")
    isin_idx = columns.index("isin")
    is_traded_idx = columns.index("is_traded")
    emitent_id_idx = columns.index("emitent_id")
    emitent_title_idx = columns.index("emitent_title")
    emitent_inn_idx = columns.index("emitent_inn")
    emitent_okpo_idx = columns.index("emitent_okpo")
    type_idx = columns.index("type")
    group_idx = columns.index("group")
    primary_board_id_idx = columns.index("primary_boardid")
    marketprice_board_id_idx = columns.index("marketprice_boardid")

    security_type_id = get_security_type_id(security_type)

    securities = [Security(
        secid=row[secid_idx],
        shortname=row[shortname_idx],
        regnumber=row[regnumber_idx],
        name=row[name_idx],
        security_type_id=security_type_id,
        isin=row[isin_idx],
        is_traded=row[is_traded_idx],
        emitent_id=row[emitent_id_idx],
        emitent_title=row[emitent_title_idx],
        emitent_inn=row[emitent_inn_idx],
        emitent_okpo=row[emitent_okpo_idx],
        type=row[type_idx],
        group=row[group_idx],
        primary_board_id=row[primary_board_id_idx],
        marketprice_board_id=row[marketprice_board_id_idx]
    ) for row in data]

    return securities


def get_securities_secids_by_type(security_type: str) -> List[str]:
    """
    Возвращает список secids ценных бумаг по типу ценной бумаги

    Parameters:
    security_type: str
        Название типа ценной бумаги

    Returns:
    Список secids ценных бумаг
    """

    engine = create_engine("postgresql+psycopg2://postgres:86754231qaZ@localhost:5434/Stocks_MOEX")
    session = Session(engine)

    security_type_id = get_security_type_id(security_type)
    securities_secids = session.query(Security.secid).filter_by(
        security_type_id=security_type_id
    ).all()
    securities_secids = [row[0] for row in securities_secids]

    return securities_secids


def get_security_id_by_secid(security_secid: str) -> int:
    try:
        engine = create_engine("postgresql+psycopg2://postgres:86754231qaZ@localhost:5434/Stocks_MOEX")
        session = Session(engine)

        security_id = session.query(Security.id).filter_by(name=security_secid).first()[0]

        return security_id
    except:
        return None


def get_stock_daily_metrics(
    columns: List[str],
    row: List[Any],
    daily_quote: Daily_Quote
) -> Stock_Daily_Metric:
    trend_cls_pr_idx = columns.index("TRENDCLSPR")

    stock_daily_metrics = Stock_Daily_Metric(
        trend_cls_pr=row[trend_cls_pr_idx],
        daily_quote=daily_quote
    )

    return stock_daily_metrics


def get_bond_daily_metrics(
    columns: List[str],
    row: List[Any],
    daily_quote: Daily_Quote
) -> Bond_Daily_Metric:
    accint_idx = columns.index("ACCINT")
    yield_close_idx = columns.index("YIELDCLOSE")
    duration_idx = columns.index("DURATION")
    bei_close_idx = columns.index("BEICLOSE")
    iri_cpi_close_idx = columns.index("IRICPICLOSE")
    mat_date_idx = columns.index("MATDATE")

    bond_daily_metrics = Bond_Daily_Metric(
        accint=row[accint_idx],
        yield_close=row[yield_close_idx],
        duration=row[duration_idx],
        bei_close=row[bei_close_idx],
        iri_cpi_close=row[iri_cpi_close_idx],
        mat_date=row[mat_date_idx],
        daily_quote=daily_quote
    )

    return bond_daily_metrics


def get_daily_quotes(
    url: str,
    params: Dict[str, str],
    security_type: str,
    limit: int = 100
) -> List[Union[Daily_Quote, Stock_Daily_Metric, Bond_Daily_Metric]]:
    """
    Создает и возвращает список объектов Daily_Quote и Stock_Daily_Metric/Bond_Daily_Metric.
    
    Parameters:
    url: str
        URL-адрес для получения данных о ценных бумагах
    params: Dict[str, str]
        Параметры GET-запроса
    security_type: str
        Тип ценной бумаги
    limit: int
        Кол-во строк, возращаемых за 1 запрос

    Returns:
        Список объектов Daily_Quote и Stock_Daily_Metric/Bond_Daily_Metric
    """

    default_url = os.path.join(url, "markets", security_type, "securities")
    securities_secids = get_securities_secids_by_type(security_type)
    results = []

    for security_secid in securities_secids:
        url = os.path.join(default_url, f"{security_secid}.json")
        start_index = 0

        while True:
            params["start"] = start_index
            json_data = get_data_by_url(url, params)
            columns = json_data["history"]["columns"]
            data = json_data["history"]["data"]
            print(len(data))

            if not len(data):
                break
            else:
                start_index += limit

            board_id_idx = columns.index("BOARDID")
            trade_date_idx = columns.index("TRADEDATE")
            num_trades_idx = columns.index("NUMTRADES")
            value_idx = columns.index("VALUE")
            open_idx = columns.index("OPEN")
            low_idx = columns.index("LOW")
            high_idx = columns.index("HIGH")
            legal_close_price_idx = columns.index("LEGALCLOSEPRICE")
            close_idx = columns.index("CLOSE")
            wa_price_idx = columns.index("WAPRICE")
            volume_idx = columns.index("VOLUME")
            currency_id_idx = columns.index("CURRENCYID")
            admitted_quote_idx = columns.index("ADMITTEDQUOTE")

            for row in data:
                security_id = get_security_id_by_secid(security_secid)
                daily_quote = Daily_Quote(
                    board_id=row[board_id_idx],
                    trade_date=row[trade_date_idx],
                    security_id=security_id,
                    num_trades=row[num_trades_idx],
                    value=row[value_idx],
                    open=row[open_idx],
                    low=row[low_idx],
                    high=row[high_idx],
                    close=row[close_idx],
                    legal_close_price=row[legal_close_price_idx],
                    wa_price=row[wa_price_idx],
                    volume=row[volume_idx],
                    currency_id=row[currency_id_idx],
                    admitted_quote=row[admitted_quote_idx]
                )

                if security_type == "shares":
                    stock_daily_metrics = get_stock_daily_metrics(columns, row, daily_quote)
                    results.extend([daily_quote, stock_daily_metrics])

                elif security_type == "bond":
                    bond_daily_metrics = get_bond_daily_metrics(columns, row, daily_quote)
                    results.extend([daily_quote, bond_daily_metrics])

                else:
                    raise ValueError("Данный тип ценной бумаги не обрабатывается функцией")
            
    return results




# print(get_securities(
#     "https://iss.moex.com/iss/securities.json",
#     params={
#         "start": "0",
#         "engine": "stock"
#     },
#     security_type="bonds"
# ))

# print(get_securities_secids_by_type("shares"))

print(get_daily_quotes(
    url="https://iss.moex.com/iss/history/engines/stock/",
    params={
        "from": "2020-01-01",
        "marketprice_board": "1"
    },
    security_type="shares"
))