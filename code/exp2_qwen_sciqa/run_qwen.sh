# python run_qwen.py \
#     --test_split test

# python add_true_false.py /root/autodl-tmp/code/exp2_qwen_sciqa/results_qwen/exp0_test_CQM-A_3_seed_10.json /root/autodl-tmp/code/delete/ScienceQA/data/scienceqa/problems.json

# python json_true_false_rationale_table.py /root/autodl-tmp/code/exp2_qwen_sciqa/results_qwen/exp0_test_CQM-A_3_seed_10.json

python plot_rationale_bins.py /root/autodl-tmp/code/exp2_qwen_sciqa/results_qwen/exp0_test_CQM-A_3_seed_10_summary.csv --bins 20 --max 7000
