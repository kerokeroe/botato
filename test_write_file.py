from functions.write_files import write_file

contents = [
    "wait, this isn't lorem ipsum",
    "lorem ipsum dolor sit amet",
    "this should not be allowed",
]

dirs = ["lorem.txt", "pkg/morelorem.txt", "/tmp/temp.txt"]

for i in range(0, len(dirs)):
    print(write_file("calculator", dirs[i], contents[i]))
