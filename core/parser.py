from bs4 import BeautifulSoup
from models.vacancy import Vacancy

class LinkedInParser:
    @staticmethod
    def parse_search_page(html: str) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")
        vacancies = []

        cards = soup.find_all("div", class_ = "base-card")

        for card in cards:
            link_tag = card.find("a", class_ = "base-card__full-link")
            title_tag = card.find("h3", class_="base-search-card__title")
            company_tag = card.find("h4", class_="base-search-card__subtitle")
            location_tag = card.find("span", class_="job-search-card__location")

            vacancy = {
                "title": title_tag.get_text(strip = True) if title_tag else "N/A",
                "company": company_tag.get_text(strip=True) if company_tag else "N/A",
                "location": location_tag.get_text(strip=True) if location_tag else "N/A",
                "link": link_tag["href"] if link_tag else "",
            }
            vacancies.append(vacancy)

        return vacancies
    
    @staticmethod
    def parse_vaccancy_page(html: str) -> dict:
        soup = BeautifulSoup(html, "html.parser")

        desc_tag = soup.find("div", class_="show-more-less-html__markup")
        description = desc_tag.get_text(strip=True) if desc_tag else ""

        criteria = {}
        criteria_tags = soup.find_all("li", class_="description__job-criteria-item")
        
        for tag in criteria_tags:
            label = tag.find("h3", class_="description__job-criteria-subheader")
            value = tag.find("span", class_="description__job-criteria-text")
            if label and value:
                criteria[label.get_text(strip=True)] = value.get_text(strip=True)

        return {
            "descriprion": description,
            "criteria": criteria,
        }

    @staticmethod
    def vacancy_from_dict(data: dict) -> Vacancy:
        seniority = data.get("criteria", {}).get("Seniority level", "")
        return Vacancy(
            title = data.get("title", ""),
            company=data.get("company", ""),
            location=data.get("location", ""),
            link=data.get("link", ""),
            description=data.get("description", ""),
            seniority_level=seniority,
        )