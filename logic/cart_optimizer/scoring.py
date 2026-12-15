from logic.cart_optimizer.types import CartPlan


def _sort_key(plan: CartPlan):
    return (
        -len(plan.items_covered),
        plan.total_cost,
        plan.total_distance_miles,
        len(plan.visits),
    )


def rank_plans(plans: list[CartPlan]) -> list[CartPlan]:
    return sorted(plans, key=_sort_key)
