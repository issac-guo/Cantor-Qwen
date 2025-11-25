cd evaluation
export DASHSCOPE_API_KEY="sk-75934e2f355d41679837b027f93bff5d"

##### multimodal-bard #####
# generate solution
python generate_response.py \
  --model qwen-vl-plus \
  --output_dir ../results/qwen \
  --output_file output.json \
  --max_num_problems 1000 \
  --save_every 10 \
  --api_key $DASHSCOPE_API_KEY

# extract answer
# python extract_answer.py \
# --output_dir ../results/bard \
# --output_file output_bard.json 

# # calculate score
# python calculate_score.py \
# --output_dir ../results/bard \
# --output_file output_bard.json \
# --score_file scores_bard.json