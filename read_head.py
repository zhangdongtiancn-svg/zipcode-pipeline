with open("data/KEN_ALL.CSV",encoding="cp932") as f:
    for i,line in enumerate(f):
        if i >= 5:
            break
        print(line)