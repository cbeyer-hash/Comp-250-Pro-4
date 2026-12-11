from collections import defaultdict, deque

import tkinter as tk
from typing import Optional, List

#the starter campis map, each is paths between 2 locations
campus_paths= [
    ["Library", "Student Union"],
    ["Library", "Science Hall"],
    ["Student Union", "Cafeteria"],
    ["Student Union", "Gym"],
    ["Cafeteria", "Dorm"],
    ["Gym", "Dorm"],
    ["Science Hall", "Parking Lot"],
    ["Parking Lot", "Admin Building"],
    ["Admin Building", "Library"],
    ["Dorm", "Health Center"]
]
#next up is a hash table with 10 buckets

hash_table: List[Optional["Node"]]=[None]*10 #none needs to be capitalized
#now for the hash funtion
def hash_function(value):
    sum_of_chars=0
    for char in value:
        sum_of_chars+=ord(char)
    return sum_of_chars % 10
#next is the hash TABLE

class Node:
    def __init__(self, value): #every node holds location name
        self.value=value

        self.next_node: Optional[Node] = None
def add(name):
    #using given hash to choose bucket from 0 to 9
    bucket=hash_function(name)
    #check 1st node
    current=hash_table[bucket]
#if bucket is empty, make this location the 1st node
    if current is None:
        hash_table[bucket]=Node(name)
        return
    #otherwise walk through linked list
    while True:
#do not insert duplicate location names
        if current.value==name:
            return
        #if end is reached, add new node there
        if current.next_node is None:
            current.next_node=Node(name)
            return
        #move to next node in current bucket
        current=current.next_node
def contains(name):
    #find bucket for name
    bucket=hash_function(name)
    current=hash_table[bucket]

    #serach every node in BUCKET
    while current is not None:
        if current.value==name:
            return True
        #move on
        current= current.next_node
    #loc not found
    return False


#the graph itself

adjacency_list=defaultdict(list)

def build_adjacency_list():
    #clear out old connection so running this wont repeat
    adjacency_list.clear()

#each pair in campus path goes betwen 2 locations
    for path in campus_paths:
        first=path[0]
        second=path[1]

        #becayse undirected graph, add both direct
        adjacency_list[first].append(second)
        adjacency_list[second].append(first)

def dfs_recursive(node,seen):
    #this is the base case
    if node in seen:
        return

    #mark location as visited then print it
    seen.add(node)
    print(node)

    #recursively visit each place
    for neighbor in adjacency_list[node]:
        dfs_recursive(neighbor,seen)

#TRAVErsal LisTs

def dfs_order(start):
    #return empty list if requested loc isnt on table
    if not contains(start):
        return[]

    #fresh set records for visited locs
    seen=set()
    order=[]

    #inner funct performs recurs
    def visit(node):
        if node in seen:
            return
        #save current loc in visit order
        seen.add(node)
        order.append(node)
        #continue thru neighbors
        for neighbor in adjacency_list[node]:
            visit(neighbor)

    #start recurs from selected loc
    visit(start)
    return order
def bfs_order(start):
    #return empty list for loc that doesn't exist
    if not contains(start):
        return[]

    #deque works as first in first out
    queue=deque()
    queue.append(start)

    #mark location when enters queue to prevent a repeat
    seen=set()
    seen.add(start)
    order=[]

    #KEEP EXPLORINg until nothing remains!!!
    while len(queue)>0:
        current=queue.popleft()
        order.append(current)

        #put each new neighbor at back
        for neighbor in adjacency_list[current]:
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append(neighbor)
    #the gui can use this list to display visit order
    return order

#THE MENU OPTIONS
def display_map():
    #print every campus spot followed by neighbors
    print("map")
    for location in adjacency_list:
        print(location+":"+",".join(adjacency_list[location]))
def lookup_location():
    #name must match capatilization and spaces exactly otherwise EROR
    name=input("Enter location name: ")

    if contains(name):
        bucket=hash_function(name)
        print(name+"is in the hash table at index"+str(bucket)+".")
    else:
        print(name+"is not in the hash table.")
def explore_dfs():
    #ask for starting point of dfs
    start=input("Enter start location for dfs: ")

    #check the table before traversing
    if not contains(start):
        print(start +"is not in the hash table.")
        return
    #each new exploration needs new empty seen set
    seen=set()
    print("\nDFS visited order:")
    dfs_recursive(start,seen)
def explore_bfs():
    #ask for start
    start=input("Enter start location for bfs: ")

    #check hash before travers

    if not contains(start):
        print(start +"is not in the hash table.")
        return
    print("Bfs visit order")
    for location in bfs_order(start):
        print(location)

def display_hash_table():
    #show all 10 buckets including ones with no locs
    print("hash table(seperate chain)")

    #loop through ech index
    for bucket in range(10):
        current=hash_table[bucket]
        names=[]

        #follow linked list to here
        while current is not None:
            names.append(current.value)
            current= current.next_node
        #print the chain or say empty buck
        if len(names)==0:
            print("bucket", str(bucket)+":", "empty")
        else:
            print("bucket", str(bucket)+":", "->".join(names))
#the gui

def launch_gui():
    #this makes a seperate window, closing it returns to menu
    window=tk.Tk()
    window.title("Campus Navigator")
    window.geometry("1000x1000")

    #explain what should be typed
    instruction=tk.Label(window,text="Type a campus location EXACTLY as shown in option 1")
    instruction.pack(pady=10)

    #entry is text box shared by all 3 buts
    entry=tk.Entry(window, width=45)
    entry.pack(pady=10)

    #result appears in this label
    result_label=tk.Label(window,text="", font=("Helvetica", 12))

    #1st button calls this funct.
    def look_up_click():
        name=entry.get()
        #check the same hash table used by opt 2
        if contains(name):
            bucket=hash_function(name)
            message=name+"is in the hash table at index"+ str(bucket)+"."
        else:
            message=name+"is not in the hash table"
        #show lookup result without exiting
        result_label.config(text=message)
    #new callback handles traversal buttons
    def explore_click(method):
        start=entry.get()

        #invalid names get same resp as lookup
        if not contains(start):
            result_label.config(text=start+"is not in the hash table")
            return
        #choose either recursive dfs or queue based bfs
        if method == "dfs":
            order=dfs_order(start)
        else:
            order=bfs_order(start)
        #this works for both options
        result_label.config(text="Visit order:"+"->".join(order))
    #standard lookup button
    look_up_button=tk.Button(window,text="Look up",command=look_up_click)
    look_up_button.pack(pady=5)

    #extra creddit stuff
    dfs_button=tk.Button(window,text="explore with dfs",command=lambda: explore_click("dfs"))
    dfs_button.pack(pady=3)

    bfs_button=tk.Button(window,text="explore with BFS",command=lambda: explore_click("bfs"))
    bfs_button.pack(pady=3)

    #show the results under buttons
    result_label.pack(pady=10)
    window.mainloop()

#the main shizzaz

def main():
    #make grapgh of campus paths
    build_adjacency_list()
    #add EACH location from campus_paths to hash table
    #add() ignores duplicates when name in mult paths
    for path in campus_paths:
        add(path[0])
        add(path[1])
    #keep menu until choosen 7
    while True:
        print("\n-- CAMPUS NAVIGATIONATOR--")
        print("1. Display campus map")
        print("2. look up a location")
        print("3. explore with dfs")
        print("4. explore with bfs")
        print("5. display hash table")
        print("6. open the GUI")
        print("7. LEAVE")
        # get user choice and call matching funct

        try:
            choice=int(input("Enter your choice: "))
        except ValueError:
            print("please enter a whole number.")
            continue
        if choice < 1 or choice > 7:
            print("please enter a number from 1 to 7.")
            continue

        if choice==1:
            display_map()
        elif choice==2:
            lookup_location()
        elif choice==3:
            explore_dfs()
        elif choice==4:
            explore_bfs()
        elif choice==5:
            display_hash_table()
        elif choice==6:
            launch_gui()
        elif choice==7:
            print("GTFO")
            break
        else:
            print("Invalid choice.")
#run da program
if __name__ == "__main__":
    main()

#the questions
#1. Hash table's big o
# opt 5 shows longest chain with 3 locations in bucket 5,
# library, to science hall, to admin building, 3 locations
#hash table lookup is usually O(1) because the hash funt points directly to BUCKET.
#well distributed buckets are short, if all n locs are in 1 bucket, we need to walk
#through N linked nodes, making the worst lookup O(n)

#2. CYCLES
# 1 cycle is library, science hall, parking lot, admin building, library
#each only used once, without seen sets, dfs would revisit already visited locations.
#due to undirected graphs, recursion could bounce back and forth infintely until recursion error
