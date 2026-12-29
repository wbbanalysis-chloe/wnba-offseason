"""Tests for player_profiles/fiba.py: reading the senior table off a FIBA page."""

from player_profiles import fiba

PAGE = """# A'Ja    Wilson

### National Team: Senior

| Year | Event | GP | PPG | RPG | APG | EFF |
| --- | --- | --- | --- | --- | --- | --- |
| [2024](https://www.fiba.basketball/en/events/womens-olympic-basketball-tournament-paris-2024/teams/usa/202993-aja-wilson) | [Paris 2024 Women's Olympic Basketball Tournament](https://www.fiba.basketball/en/events/womens-olympic-basketball-tournament-paris-2024/teams/usa/202993-aja-wilson) | 6 | 18.7 | 10.2 | 1.8 | 25.7 |
| [2018](https://www.fiba.basketball/en/events/fiba-womens-basketball-world-cup-6370/teams/usa/202993-aja-wilson) | [FIBA Women's Basketball World Cup](https://www.fiba.basketball/en/events/fiba-womens-basketball-world-cup-6370/teams/usa/202993-aja-wilson) | 6 | 10 | 4 | 1 | 10.8 |
| Total Average | - | 15.1 | 7.1 | 1.6 | 19.9 |

### National Team: Youth

| Year | Event | GP | PPG | RPG | APG | EFF |
| --- | --- | --- | --- | --- | --- | --- |
| [2015](https://www.fiba.basketball/en/events/fiba-u19-womens-world-championship-6295/teams/united-states-of-america/202993-aja-wilson) | [FIBA U19 Women’s World Championship](https://www.fiba.basketball/en/events/fiba-u19-womens-world-championship-6295/teams/united-states-of-america/202993-aja-wilson) | 7 | 18.3 | 8.4 | 2.3 | 18.7 |
"""


def test_parse_reads_senior_rows_only():
    rows = fiba.parse_profile_markdown(PAGE)
    assert [r["year"] for r in rows] == [2024, 2018]  # no youth row, no total row
    assert rows[0]["games"] == 6 and rows[0]["ppg"] == 18.7 and rows[0]["rpg"] == 10.2
    assert rows[0]["event_slug"] == "womens-olympic-basketball-tournament-paris-2024"
    assert rows[0]["team_slug"] == "usa"


def test_parse_page_without_senior_table():
    assert fiba.parse_profile_markdown("# Someone\n\n### Club Competition\n") == []


def test_team_name():
    assert fiba.team_name("united-states-of-america") == "USA"
    assert fiba.team_name("new-zealand") == "New Zealand"
