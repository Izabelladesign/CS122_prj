"""Integration boundary for Tabby's scoring system.

This placeholder checks only minimum bouquet size and budget.
It does NOT implement the proposal's 100-point scoring rules.
"""


def check_order(customer, bouquet):
    if len(bouquet.stems) < 2:
        return {'accepted': False, 'message': 'Choose at least 2 stems.'}
    return {
        'accepted': True,
        'message': f'Bouquet submitted (${bouquet.total}/${customer.budget}). Scoring pending!',
    }
