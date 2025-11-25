# python run_cantor.py --output_root ./results4000 --test_number 5000
# python add_rationale_length.py results4000/qwen-vl-plus/exp0_test_CQM-A_3_seed_10.json

# python json_true_false_rationale_table.py results4000/qwen-vl-plus/exp0_test_CQM-A_3_seed_10.json


# python plot_rationale_bins.py results4000/qwen-vl-plus/exp0_test_CQM-A_3_seed_10_summary.csv --bins 20 

python add_attributes.py /root/autodl-tmp/code/exp2_qwen_sciqa/results_qwen/exp0_test_CQM-A_3_seed_10.json /root/autodl-tmp/code/delete/ScienceQA/data/scienceqa/problems.json

# python Count_attributes.py /root/autodl-tmp/code/exp3_cantor_sciqa/results4000/qwen-vl-plus/exp0_test_CQM-A_3_seed_10.json