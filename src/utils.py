from models import SingleDayTemp
from rich.console import Console
from rich.table import Table



def print_table(data:list[SingleDayTemp]):
    """
    Prints the list of basemodels that form the formated query result.

    REMEMBER to update when increasing fetcher.
    """
    if not data:
        print("Sorry no data avaulable?")
        return None
    fetched_at = data[0].fetched_at
    table = Table(title=f"Queried data, fetched at {fetched_at.strftime(r"%Y/%m/%d")}")

    table.add_column("Date", justify='center')
    table.add_column("Max Temp \n \u00b0C",justify='right',style='red')
    table.add_column("Min Temp \n \u00b0C",justify='right', style='cyan')

    for entry in data:
        col = (entry.time.isoformat(), f"{entry.temperature_2m_max:.1f}", f"{entry.temperature_2m_min:.1f}")
        table.add_row(*col)

    console = Console()
    console.print(table)
