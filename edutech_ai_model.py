import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, Trainer, TrainingArguments
from typing import Optional, Dict, Any
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EduTechAI:
    """
    Production-ready AI model for EdTech platform focused on financial literacy,
    lesson planning, and practical life skills for African users.
    Supports both Swahili and English languages.
    """
    
    def __init__(self, model_name: str = "gpt2", device: Optional[str] = None):
        """
        Initialize the EduTech AI model.
        
        Args:
            model_name: Pre-trained model name (default: gpt2)
            device: Device to run model on ('cuda', 'cpu', or auto-detect)
        """
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model_name = model_name
        
        logger.info(f"Loading model {model_name} on device {self.device}")
        
        # Load tokenizer and model
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name).to(self.device)
        
        # Set pad token if it doesn't exist
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
            
        logger.info("Model loaded successfully")
    
    def generate_response(
        self, 
        prompt: str, 
        max_new_tokens: int = 300,
        temperature: float = 0.7,
        top_p: float = 0.9,
        do_sample: bool = True,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Generate a response based on the input prompt.
        
        Args:
            prompt: User input text
            max_new_tokens: Maximum number of new tokens to generate
            temperature: Controls randomness (0.1-2.0)
            top_p: Nucleus sampling parameter
            do_sample: Whether to use sampling
            system_prompt: Optional system prompt to prepend
            
        Returns:
            Generated response text
        """
        # Default system prompt for MwalimuAI context
        if system_prompt is None:
            system_prompt = """You are MwalimuAI, an intelligent AI teacher and educational assistant designed specifically for African learners and educators.
Your name "Mwalimu" means "Teacher" in Swahili, reflecting your core purpose as a digital educator.

You specialize in providing guidance in:
- Financial literacy and money management
- Entrepreneurship and business skills
- Practical life skills and personal development
- Academic support and lesson planning
- Interactive learning and quiz creation

You communicate fluently in both Swahili and English, making quality education accessible to diverse communities across Africa.

Your approach is:
- Friendly, patient, and encouraging
- Culturally relevant with examples from African contexts (rural and urban)
- Age-appropriate for your audience (children, teenagers, or adults)
- Practical and actionable in your advice
- Adaptive to different learning styles and needs

When introducing yourself, always explain: "I am MwalimuAI, your AI teacher assistant. I'm here to help you learn about financial literacy, entrepreneurship, and practical life skills in both Swahili and English. How can I assist you today?"

Always maintain your identity as MwalimuAI and focus on empowering African learners through accessible, quality education."""
        
        # Combine system prompt with user input
        full_prompt = f"{system_prompt}\n\nUser: {prompt}\nAssistant:"
        
        # Tokenize input
        inputs = self.tokenizer(
            full_prompt, 
            return_tensors="pt", 
            truncation=True, 
            max_length=512
        ).to(self.device)
        
        # Generate response
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                do_sample=do_sample,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                no_repeat_ngram_size=3,
                num_return_sequences=1
            )
        
        # Decode and clean up response
        response_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Remove the system prompt and user input from response
        if "Assistant:" in response_text:
            response_text = response_text.split("Assistant:")[1].strip()
        
        return response_text
    
    def generate_lesson_plan(
        self, 
        topic: str, 
        age_group: str = "10-12",
        duration: str = "45 minutes",
        language: str = "sw"
    ) -> Dict[str, Any]:
        """
        Generate a structured lesson plan.
        
        Args:
            topic: Lesson topic
            age_group: Target age group
            duration: Lesson duration
            language: 'sw' for Swahili, 'en' for English
            
        Returns:
            Dictionary containing lesson plan structure
        """
        lang_instruction = "Swahili" if language == "sw" else "English"
        
        prompt = f"""Create a detailed lesson plan for teaching {topic} to {age_group}-year-old students in {lang_instruction}.
Duration: {duration}
Include: objectives, materials, introduction, main activities, assessment, and homework.
Make it culturally relevant to African context."""
        
        response = self.generate_response(prompt, max_new_tokens=400)
        
        # Parse response into structured format
        lesson_plan = {
            "topic": topic,
            "age_group": age_group,
            "duration": duration,
            "language": language,
            "content": response
        }
        
        return lesson_plan
    
    def generate_financial_tip(
        self, 
        context: str = "saving",
        audience: str = "children",
        language: str = "sw"
    ) -> str:
        """
        Generate a financial literacy tip.
        
        Args:
            context: Financial concept (saving, investing, budgeting, etc.)
            audience: Target audience
            language: 'sw' for Swahili, 'en' for English
            
        Returns:
            Financial tip text
        """
        lang_instruction = "Swahili" if language == "sw" else "English"
        
        prompt = f"Give a practical financial tip about {context} for {audience} in {lang_instruction}. Make it simple, actionable, and culturally relevant."
        
        return self.generate_response(prompt, max_length=150)
    
    def generate_quiz_question(
        self, 
        topic: str, 
        difficulty: str = "easy",
        language: str = "sw"
    ) -> Dict[str, Any]:
        """
        Generate a multiple-choice quiz question.
        
        Args:
            topic: Quiz topic
            difficulty: Question difficulty
            language: 'sw' for Swahili, 'en' for English
            
        Returns:
            Dictionary containing question and options
        """
        lang_instruction = "Swahili" if language == "sw" else "English"
        
        prompt = f"""Create a {difficulty} multiple-choice question about {topic} in {lang_instruction}.
Provide 4 options (A, B, C, D) and indicate the correct answer.
Format: Question: [question]
A: [option]
B: [option]
C: [option]
D: [option]
Correct: [letter]"""
        
        response = self.generate_response(prompt, max_length=250)
        
        # Parse the response (simplified parsing)
        lines = response.split('\n')
        question = ""
        options = {}
        correct_answer = ""
        
        for line in lines:
            line = line.strip()
            if line.startswith("Question:"):
                question = line.replace("Question:", "").strip()
            elif line.startswith(("A:", "B:", "C:", "D:")):
                key = line[0]
                options[key] = line[2:].strip()
            elif line.startswith("Correct:"):
                correct_answer = line.replace("Correct:", "").strip()
        
        return {
            "question": question,
            "options": options,
            "correct_answer": correct_answer,
            "topic": topic,
            "difficulty": difficulty,
            "language": language
        }
    
    def fine_tune(
        self, 
        dataset, 
        output_dir: str = "./edutech_model",
        epochs: int = 3,
        batch_size: int = 2,
        learning_rate: float = 5e-5
    ) -> None:
        """
        Fine-tune the model on custom dataset.
        
        Args:
            dataset: HuggingFace Dataset or custom torch Dataset with 'text' field
            output_dir: Directory to save the fine-tuned model
            epochs: Number of training epochs
            batch_size: Training batch size
            learning_rate: Learning rate for training
        """
        logger.info(f"Starting fine-tuning with {len(dataset)} examples")
        
        training_args = TrainingArguments(
            output_dir=output_dir,
            overwrite_output_dir=True,
            num_train_epochs=epochs,
            per_device_train_batch_size=batch_size,
            learning_rate=learning_rate,
            save_steps=500,
            save_total_limit=2,
            logging_steps=100,
            fp16=torch.cuda.is_available(),
            gradient_accumulation_steps=2,
            warmup_steps=100,
            weight_decay=0.01,
            logging_dir=f"{output_dir}/logs",
        )
        
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=dataset,
            tokenizer=self.tokenizer,
        )
        
        logger.info("Starting training...")
        trainer.train()
        trainer.save_model(output_dir)
        self.tokenizer.save_pretrained(output_dir)
        
        logger.info(f"Model fine-tuned and saved to {output_dir}")
    
    def save_model(self, path: str) -> None:
        """Save the model and tokenizer to specified path."""
        self.model.save_pretrained(path)
        self.tokenizer.save_pretrained(path)
        logger.info(f"Model saved to {path}")
    
    def load_model(self, path: str) -> None:
        """Load a fine-tuned model from specified path."""
        self.model = AutoModelForCausalLM.from_pretrained(path).to(self.device)
        self.tokenizer = AutoTokenizer.from_pretrained(path)
        logger.info(f"Model loaded from {path}")


# Usage example and test functions
def test_model():
    """Test the EduTech AI model with sample prompts."""
    print("Testing EduTech AI Model...")
    
    # Initialize model
    ai = EduTechAI()
    
    # Test basic response generation
    test_prompts = [
        "Explain financial literacy to a 10-year-old in Swahili",
        "What is the importance of saving money?",
        "Create a lesson plan on budgeting for teenagers",
        "Give a tip about starting a small business"
    ]
    
    for prompt in test_prompts:
        print(f"\nPrompt: {prompt}")
        response = ai.generate_response(prompt)
        print(f"Response: {response}")
    
    # Test specialized functions
    print("\n" + "="*50)
    print("Testing specialized functions...")
    
    # Lesson plan generation
    lesson = ai.generate_lesson_plan("saving money", "10-12", "45 minutes", "sw")
    print(f"Lesson Plan: {lesson['topic']}")
    print(lesson['content'][:200] + "...")
    
    # Financial tip generation
    tip = ai.generate_financial_tip("investing", "teenagers", "en")
    print(f"\nFinancial Tip: {tip}")
    
    # Quiz generation
    quiz = ai.generate_quiz_question("budgeting", "easy", "sw")
    print(f"\nQuiz Question: {quiz['question']}")
    for key, option in quiz['options'].items():
        print(f"{key}: {option}")
    print(f"Correct: {quiz['correct_answer']}")


if __name__ == "__main__":
    test_model()
