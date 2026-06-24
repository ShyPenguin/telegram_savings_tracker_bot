from datetime import datetime
from typing import Optional
from utils.errors import ValidationError
import calendar

def parse_filter_args(
    args: list[str],
) -> tuple[datetime, datetime]:
    now = datetime.now()
    day = []
    month = []
    year = []
    
    for arg in args:
        if arg.startswith(("d=", "day=")):
            day = arg.split("=", 1)[1].split(",")
        elif arg.startswith(("m=", "month=")):
            month = arg.split("=", 1)[1].split(",")
        elif arg.startswith(("y=", "year=")):
            year = arg.split("=", 1)[1].split(",")

    start_year = int(year[0]) if len(year) > 0 else now.year
    end_year = int(year[1]) if len(year) > 1 else start_year
    
    if len(month) == 0 and len(day) == 0:
        start_date = datetime.strptime(
            f"{1}/{1}/{start_year}",
            "%m/%d/%Y"
        )
        end_date = datetime.strptime(
            f"{12}/{31}/{end_year}",
            "%m/%d/%Y"
        )
        if start_date > end_date:
            raise ValidationError("End date should be later than start date")
        return start_date, end_date
    
    # Month
    start_month = int(month[0]) if len(month) > 0 else now.month
    end_month = int(month[1]) if len(month) > 1 else start_month

    # Day
    if len(day) > 0:
        start_day = int(day[0])
        end_day = int(day[1]) if len(day) > 1 else start_day
    elif len(month) > 0:
        # If only month is provided
        start_day = 1
        end_day = calendar.monthrange(end_year, end_month)[1]
    else:
        start_day = now.day
        end_day = start_day
    
    start_date = datetime.strptime(
        f"{start_month}/{start_day}/{start_year}",
        "%m/%d/%Y"
    )

    end_date = datetime.strptime(
        f"{end_month}/{end_day}/{end_year}",
        "%m/%d/%Y"
    )
    
    if start_date > end_date:
        raise ValidationError("End date should be later than start date")
    
    return start_date, end_date

    
def parse_items_get_args(args: list[str]) -> tuple[Optional[int], Optional[int]]:
    head = None
    tail = None if check_has_date(args) else 10  #by default, get only the latest 10 items
    for arg in args:
        match arg.split("=", 1):
            case ["head", value]:
                head = int(value)
                tail = None
            case ["h", value]:
                head = int(value)
                tail = None
            case ["tail", value]:
                tail = int(value)
                head = None
            case ["t", value]:
                tail = int(value)
                head = None
            case _:
                pass 
    # if check > 1: commenting out for now.. it forces either naman
    #     raise ValidationError("head OR tail not both.")
    return head, tail

def check_has_date(args: list[str]) -> bool:
    for arg in args:
        if arg.startswith(("d=", "day=")):
            return True
        elif arg.startswith(("m=", "month=")):
            return True
        elif arg.startswith(("y=", "year=")):
            return True
        
    return False

def parse_date_args(args: list[str]):
    now = datetime.now()
    list = args.split("/")
    
    month = list[0]
    day=list[1]
    year = int(list[2]) if len(list) > 2 else now.year
    
    return datetime.strptime(
        f"{month}/{day}/{year}",
        "%m/%d/%Y"
    )