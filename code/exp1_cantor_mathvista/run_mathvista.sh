# cd evaluation
export DASHSCOPE_API_KEY="sk-75934e2f355d41679837b027f93bff5d"

### multimodal-qwen #####
# generate solution
# python generate_response.py \
#   --model qwen-vl-plus \
#   --output_dir /root/autodl-tmp/code/exp1_cantor_mathvista/results_cantor \
#   --output_file output_cantor3.json \
#   --max_num_problems 1000 \
#   --save_every 10 \
#   --api_key $DASHSCOPE_API_KEY

# python extract_answer.py \
#   --results_file_path "/root/autodl-tmp/code/exp1_cantor_mathvista/results_cantor/output_cantor3.json" \
#   --response_label response \
#   --quick_extract \
#   --save_every 10 \
#   --max_num_problems 1000

# python calculate_score.py \
#   --dataset_name /root/autodl-tmp/data/AI4Math/MathVista \
#   --ground_truth_file_path /root/autodl-tmp/code/exp1_cantor_mathvista/ground_truth \
#   --output_dir  /root/autodl-tmp/code/exp1_cantor_mathvista/results_cantor \
#   --output_file output_cantor3.json \
#   --score_file scores_output3.json


# extract answer
# python extract_answer.py \
# --output_dir ../results/bard \
# --output_file output_bard.json 

#calculate score
# python calculate_score.py \
# --output_dir ../results_cantor\
# --output_file output_cantor3.json \
# --score_file scores_cantor3.json


# python add_rationale_length.py /root/autodl-tmp/code/exp1_cantor_mathvista/results_cantor/output_cantor3.json

python json_true_false_rationale_table.py /root/autodl-tmp/code/exp1_cantor_mathvista/results_cantor/output_cantor3.json

# python plot_rationale_bins.py /root/autodl-tmp/code/exp1_cantor_mathvista/results_cantor/output_cantor3_summary.csv --bins 20 --max 7000

# python plot_rationale_bins.py /root/autodl-tmp/code/exp1_cantor_mathvista/results_cantor/output_cantor3_summary.csv --bins 20 

# python test1.py /root/autodl-tmp/code/exp1_cantor_mathvista/results_cantor/output_cantor3_summary.csv --bins 20 