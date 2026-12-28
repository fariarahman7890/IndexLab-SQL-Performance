import argparse
import json
from pathlib import Path
from app.benchmark import benchmark,save
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--rows",type=int,default=100000)
    parser.add_argument("--repeats",type=int,default=5)
    parser.add_argument("--output",default="output")
    a=parser.parse_args()
    p=Path(a.output);p.mkdir(parents=True,exist_ok=True)
    result=benchmark(p/"positions.db",a.rows,a.repeats)
    save(result,p);print(json.dumps(result,indent=2))
if __name__=="__main__":main()
