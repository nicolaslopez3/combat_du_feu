
from app.models.forest import Forest

def random_forest_gen():
    import random
    num_trees = random.randint(5, 20)
    forest = Forest(num_trees)
    print(f"Generated a forest with {num_trees} trees.")