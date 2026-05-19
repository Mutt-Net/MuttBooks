from datetime import date
from backend.extensions import db
from backend.models import TaxObligation


def seed_tax_obligations():
    if TaxObligation.query.first():
        return

    today = date.today()
    for year in range(today.year, today.year + 3):
        obligations = [
            TaxObligation(
                type='Self Assessment',
                due_date=date(year, 1, 31),
                status='upcoming',
                notes=f'Self Assessment tax return — tax year {year - 2}/{year - 1}',
            ),
            TaxObligation(
                type='Payment on Account (1st)',
                due_date=date(year, 1, 31),
                status='upcoming',
                notes=f'First payment on account — {year}/{year + 1}',
            ),
            TaxObligation(
                type='Payment on Account (2nd)',
                due_date=date(year, 7, 31),
                status='upcoming',
                notes=f'Second payment on account — {year - 1}/{year}',
            ),
        ]
        for ob in obligations:
            db.session.add(ob)
    db.session.commit()
