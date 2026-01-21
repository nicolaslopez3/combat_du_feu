
def tab_values(nH, nT, nP):
    tab = 0
    for i in range(5):
        tab = [tab for j in range(nP)]
        tab = [tab for j in range(nT)]
        tab = [tab for j in range(nH)]
    for P0 in range(nP):
        for T0 in range(nT):
            for H0 in range(nH):
                for P1 in range(nP):
                    for T1 in range(nT):
                        for H1 in range(nH):
                            for P2 in range(nP):
                                for T2 in range(nT):
                                    for H2 in range(nH):
                                        for P3 in range(nP):
                                            for T3 in range(nT):
                                                for H3 in range(nH):
                                                    for P4 in range(nP):
                                                        for T4 in range(nT):
                                                            for H4 in range(nH):
                                                                tab[P0][T0][H0][P1][T1][H1][P2][T2][H2][P3][T3][H3][P4][T4][H4] = 1



