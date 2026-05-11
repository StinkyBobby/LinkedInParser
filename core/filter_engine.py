from config.filters.matchers import VacancyMatcher
from models.vacancy import Vacancy


class FilterEngine:
    def __init__(self, matcher: VacancyMatcher | None = None) -> None:
        self.matcher = matcher or VacancyMatcher()

    def filter_vacancies(self, vacancies: list[Vacancy]) -> list[Vacancy]:
        results = []
        for vacancy in vacancies:
            if self.matcher.matches(
                title=vacancy.title,
                description=vacancy.description,
            ):
                results.append(vacancy)
        return results
