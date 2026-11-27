import argparse
from .core import run

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('data')
    parser.add_argument('--out-dir',default='report-run')
    args=parser.parse_args()
    result=run(args.data,args.out_dir)
    for name,v in result['diagnostic_splits'].items():
        print(f"{name}: {v['shared_batches']} shared batches, MAE {v['batch_memory_mae']:.3f}")
    v=result['forward']
    print(f"Forward test ({v['locked_model']}): MAE {v['test_mae']:.3f}")
