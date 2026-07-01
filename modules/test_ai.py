from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM
)

# =====================================================
# LOAD TOKENIZER
# =====================================================

tokenizer = AutoTokenizer.from_pretrained(
    "google/flan-t5-small"
)

# =====================================================
# LOAD MODEL
# =====================================================

model = AutoModelForSeq2SeqLM.from_pretrained(
    "google/flan-t5-small"
)

# =====================================================
# INPUT PROMPT
# =====================================================

prompt = """
Child Age: 5 months

BMI: 16.5

Symptoms:
low appetite and mild fever

Provide healthcare suggestions for parents.
"""

# =====================================================
# TOKENIZE INPUT
# =====================================================

inputs = tokenizer(
    prompt,
    return_tensors="pt"
)

# =====================================================
# GENERATE RESPONSE
# =====================================================

outputs = model.generate(
    **inputs,
    max_new_tokens=80
)

# =====================================================
# DECODE RESPONSE
# =====================================================

response = tokenizer.decode(
    outputs[0],
    skip_special_tokens=True
)

# =====================================================
# PRINT RESPONSE
# =====================================================

print("\nAI RESPONSE:\n")

print(response)