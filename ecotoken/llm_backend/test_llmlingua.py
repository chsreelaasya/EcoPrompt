# from llmlingua import PromptCompressor

# # Use LLMLingua-2
# compressor = PromptCompressor(
#     model_name="microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank",
#     use_llmlingua2=True,
#     device_map="cpu"  # Force CPU
# )

# original_prompt ="""
# Explain how artificial intelligence can help in solving environmental challenges like deforestation,
# water scarcity, and air pollution, including real-world examples and data-driven solutions.
# """

# results = compressor.compress_prompt_llmlingua2(
#     original_prompt,
#     rate=0.6,
#     force_tokens=['\n', '.', '!', '?', ','],
#     chunk_end_tokens=['.', '\n'],
#     return_word_label=True,
#     drop_consecutive=True
# )

# print("Compressed prompt:", results['compressed_prompt'])
# print("Original tokens:", results['origin_tokens'])
# print("Compressed tokens:", results['compressed_tokens'])
# print("Compression rate:", results['rate'])

# # Optional: annotated token results
# word_sep = "\t\t|\t\t"
# label_sep = " "
# lines = results["fn_labeled_original_prompt"].split(word_sep)
# annotated_results = []
# for line in lines:
#     word, label = line.split(label_sep)
#     annotated_results.append((word, '+') if label == '1' else (word, '-'))

# print("Annotated results (first 10 tokens):")
# for word, label in annotated_results[:10]:
#     print(f"{word} {label}")