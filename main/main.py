from typing import Union

import kbodata
from fastapi import FastAPI
from kbodata.get import schedule
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from pydantic import BaseModel

app = FastAPI()

# 크롬 옵션 설정
def get_chrome_options():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")      # GUI 없이 실행
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    return options

class DateRequest(BaseModel):
    year: int
    month: int
    day: int


@app.post("/")
def read_root(req: DateRequest):
    # webdriver-manager가 자동으로 맞는 드라이버를 다운로드 → 경로 반환
    driver_path = ChromeDriverManager().install()

    # driver_path를 schedule 함수에 직접 전달
    day = schedule.get_daily_schedule(req.year, req.month, req.day, driver_path)
    day_data = kbodata.get_game_data(day, driver_path)

    # DataFrame → dict 변환
    plan = day.to_dict(orient="records")

    # 해당 날짜 기준 점수판 가져오기
    scoreboard = kbodata.scoreboard_to_Dict(day_data)

    print(day)
    return {
        "scoreboard": scoreboard,
        "day": plan
    }


# 웹 테스트 용 API
@app.get("/")
def read_root():
    # webdriver-manager가 자동으로 맞는 드라이버를 다운로드 → 경로 반환
    driver_path = ChromeDriverManager().install()

    # driver_path를 schedule 함수에 직접 전달
    day = schedule.get_daily_schedule(2025, 9, 10, driver_path)
    day_data = kbodata.get_game_data(day, driver_path)

    # DataFrame → dict 변환
    plan = day.to_dict(orient="records")

    # 해당 날짜 기준 점수판 가져오기
    scoreboard = kbodata.scoreboard_to_Dict(day_data)

    return {
        "scoreboard": scoreboard,
        "day": plan
    }

@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}
