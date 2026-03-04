
from app.models.forest import Forest

size_forest = 40
step_length = 1
dt = 1
forest = Forest(size_forest, step_length, dt)
forest.init_forest()
N_step = 10000
forest.propagation(N_step)
forest.fenetre.mainloop()