import typer
from rich.console import Console
from rich.table import Table

from config.filters.matchers import VacancyMatcher
from core.filter_engine import FilterEngine
from core.storage import Storage
from models.vacancy import Vacancy

app = typer.Typer()
console = Console()


@app.command()
def search(
    keywords: str = typer.Argument(..., help="Ключевые слова для поиска, например 'Go Intern'"),
    location: str = typer.Option("", "--location", "-l", help="Город или страна"),
) -> None:
    console.print(f"[bold green]Ищу:[/bold green] {keywords}")
    if location:
        console.print(f"[bold green]Локация:[/bold green] {location}")

    from core.client import LinkedInClient
    from core.parser import LinkedInParser

    client = LinkedInClient()
    parser = LinkedInParser()

    params = {
        "keywords": keywords,
        "location": location,
        "f_TPR": "r604800", 
        "start": 0,
    }

    try:
        response = client.get("/jobs/search/", params=params)
        console.print(f"[dim]Статус ответа: {response.status_code}[/dim]")

        raw_vacancies = parser.parse_search_page(response.text)
        console.print(f"[dim]Найдено на странице: {len(raw_vacancies)}[/dim]")

        if not raw_vacancies:
            console.print("[yellow]LinkedIn не вернул вакансий. Попробуй другие ключевые слова.[/yellow]")
            return

        matcher = VacancyMatcher(include_keywords=keywords.split())
        engine = FilterEngine(matcher=matcher)
        storage = Storage()

        vacancies = []
        for raw in raw_vacancies:
            v = parser.vacancy_from_dict(raw)
            vacancies.append(v)

        results = engine.filter_vacancies(vacancies)

        if not results:
            console.print("[yellow]Все вакансии отфильтрованы[/yellow]")
            return

        table = Table(title=f"Результаты: {keywords}")
        table.add_column("Title", style="cyan")
        table.add_column("Company", style="magenta")
        table.add_column("Location", style="green")
        table.add_column("Link", style="blue")

        for v in results:
            saved = storage.save_vacancy(v)
            status = "✅" if saved else "⏭"
            table.add_row(f"{status} {v.title}", v.company, v.location, v.link)

        console.print(table)
        console.print(f"\n[bold]Всего в базе:[/bold] {storage.count()}")

    except Exception as e:
        import traceback
        console.print(f"[red]Ошибка: {e}[/red]")
        console.print(f"[dim]{traceback.format_exc()}[/dim]")


@app.command()
def list_all() -> None:
    storage = Storage()
    rows = storage.get_all()

    if not rows:
        console.print("[yellow]База пуста[/yellow]")
        return

    table = Table(title="Сохранённые вакансии")
    table.add_column("ID", style="dim")
    table.add_column("Title", style="cyan")
    table.add_column("Company", style="magenta")
    table.add_column("Location", style="green")
    table.add_column("Seniority", style="yellow")

    for row in rows:
        table.add_row(
            str(row["id"]),
            row["title"],
            row["company"],
            row["location"],
            row["seniority_level"],
        )

    console.print(table)


if __name__ == "__main__":
    app()
