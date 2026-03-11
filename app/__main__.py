
from app.models.forest import Forest



size_forest = 40
N_step = 10000

forest = Forest(size_forest)
forest.init_rnd_forest()
print("Forest initialized. Starting propagation...")
forest.propagation(N_step)
forest.fenetre.mainloop()