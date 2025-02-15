from multiprocess import Process, Queue
import numpy as np

z = [1,2,3,4,5]
y = ['a','b','c','d','e']
a = []

def f(q):
    a=q.get()
    z = a[0]
    y = a[1]
    print("hier" + str(z) + " " + y)
    q.put(z**2)
processes = []
queues = []
if __name__ == '__main__':

    for i in range(0,len(z)):
        q = Queue()
        q.put([z[i],y[i]])
        p = Process(target=f, args=[q])
        p.start()
        queues.append(q)
        processes.append(p)


for p in processes:
    p.join()
    print(queues[processes.index(p)].get())



'''
a = list()
for i in range(0,5):
    a.append(list())
print(a)

for i in range(0,5):
    a[i].append(i)
print(a)
#rows, cols = (3, 5)
#arr = [[0]*cols]*rows
#print(arr)
'''