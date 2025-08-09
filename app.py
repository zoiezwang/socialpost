import streamlit as st
from typing import Dict, List
import json

# Try to import openai, but don't fail if it's not available
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# Configure the page
st.set_page_config(
    page_title="Social Media Post Generator",
    page_icon="📱",
    layout="wide"
)

# Initialize session state
if 'generated_posts' not in st.session_state:
    st.session_state.generated_posts = []

def load_example_posts() -> Dict[str, List[str]]:
    """Load example posts for few-shot prompting based on VectorChord's tone"""
    return {
        "linkedin": [
            "New benchmark results: VectorChord achieves 2x higher QPS than pgvector with equivalent recall on the GIST dataset. When scaling matters, architecture choices become critical. What's your experience with vector database performance at scale? #VectorDB #PostgreSQL #Performance",
            "Just released VectorChord 0.4 with advanced I/O optimizations. Key insight: Traditional HNSW struggles with 100M+ vectors due to memory requirements (40GB for 10M vectors). Our IVF+RaBitQ approach changes the game. Technical deep-dive in comments 👇",
            "Cost comparison: Store 400k vectors for $1 with VectorChord vs competitors charging 6-26x more. Sometimes the best solution isn't the most popular one. Here's how we achieved 100x faster distance calculations..."
        ],
        "twitter": [
            "Vector search hot take: HNSW isn't always better than IVF. With RaBitQ quantization, we're getting 2x better QPS 🚀 #VectorDB",
            "Plot twist: Compressing 32-bit vectors to 1-bit actually improves performance when done right. Math is beautiful 📊",
            "TIL: You can store 100M vectors on a $250/month machine. Scale doesn't always mean expensive cloud bills 💰"
        ],
        "reddit": [
            "Been working on PostgreSQL vector search for years. Just realized most people assume you need specialized vector DBs for scale. You don't. Here's how we store 100M vectors on a single machine for $250/month...",
            "Update on our vector search benchmarks: Turns out IVF can outperform HNSW when properly optimized. The key is RaBitQ quantization + fast scan. Happy to share technical details if anyone's interested.",
            "PSA for anyone building RAG systems: If you're already using PostgreSQL, you might not need a separate vector database. VectorChord lets you do everything in one system. Not trying to sell anything, just sharing what we've learned."
        ],
        "instagram": [
            "When your vector search handles 100M records on a single machine 💪 Sometimes the best tech solutions are the most elegant ones. #TechLife #VectorDB #PostgreSQL",
            "That feeling when your benchmark results are 2x better than expected 📈 Performance optimization is an art and a science. #Developer #Performance",
            "Building the future of vector search, one commit at a time ⚡ Open source makes everything possible. #OpenSource #TechInnovation"
        ],
        "facebook": [
            "Excited to share that VectorChord can now store 400,000 vectors for just $1! This could be a game-changer for companies building AI applications without breaking the bank. The key breakthrough was our IVF+RaBitQ approach that compresses vectors while maintaining accuracy.",
            "Just published detailed benchmark results comparing vector databases. It's fascinating how different architectures perform at scale. PostgreSQL continues to surprise us with its versatility - who knew it could be such a powerful vector database?",
            "Working on cost-efficient vector search has taught us that sometimes the most obvious solution (specialized vector DBs) isn't always the best one. Sometimes the answer is right in front of you - in this case, good old PostgreSQL with the right optimizations."
        ]
    }

def create_few_shot_prompt(platform: str, blog_content: str, example_posts: List[str]) -> str:
    """Create a few-shot prompt for the AI"""
    
    examples = "\n\n".join([f"Example {i+1}: {post}" for i, post in enumerate(example_posts)])
    
    platform_guidelines = {
        "linkedin": "Professional, thought-provoking, industry insights, use relevant hashtags",
        "twitter": "Concise, engaging, casual but smart, trending topics, emojis welcome",
        "reddit": "Conversational, helpful, authentic, community-focused, avoid marketing speak",
        "instagram": "Visual-focused, lifestyle oriented, use relevant hashtags, engaging captions",
        "facebook": "Community-focused, longer form ok, conversational, shareable"
    }
    
    prompt = f"""
You are a social media expert helping convert blog content into {platform} posts that match a specific brand tone.

Platform: {platform}
Guidelines: {platform_guidelines.get(platform, "Engaging and appropriate for the platform")}

Here are examples of the brand's existing {platform} posts:

{examples}

Based on these examples, analyze the brand's tone and style, then convert the following blog content into 3 different {platform} posts that match this tone:

Blog Content:
{blog_content}

Generate 3 different post variations that:
1. Match the tone and style of the example posts
2. Are appropriate for {platform}
3. Extract key insights from the blog content
4. Include relevant hashtags/formatting for the platform

Post 1:
Post 2:
Post 3:
"""
    return prompt

def generate_posts(blog_content: str, platform: str, api_key: str, example_posts: List[str]) -> List[str]:
    """Generate social media posts using OpenAI API"""
    if not OPENAI_AVAILABLE:
        # Return mock posts for demonstration
        return [
            f"[DEMO] {platform.title()} Post 1: This is a sample post generated from your blog content about VectorChord. In the real version, this would be AI-generated content matching your tone.",
            f"[DEMO] {platform.title()} Post 2: Another sample post that would normally be created using AI to match your brand voice and platform style.",
            f"[DEMO] {platform.title()} Post 3: A third variation that the AI would generate based on your blog content and example posts."
        ]
    
    try:
        client = openai.OpenAI(api_key=api_key)
        
        prompt = create_few_shot_prompt(platform, blog_content, example_posts)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # Changed from gpt-4 to gpt-3.5-turbo (widely available)
            messages=[
                {"role": "system", "content": "You are a social media expert specializing in tone-matched content creation."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.7
        )
        
        # Parse the response to extract individual posts
        content = response.choices[0].message.content
        posts = []
        
        # Simple parsing - you might want to make this more robust
        lines = content.split('\n')
        current_post = ""
        
        for line in lines:
            if line.startswith("Post "):
                if current_post:
                    posts.append(current_post.strip())
                current_post = ""
            else:
                current_post += line + "\n"
        
        if current_post:
            posts.append(current_post.strip())
            
        return posts[:3]  # Return max 3 posts
        
    except Exception as e:
        st.error(f"Error generating posts: {str(e)}")
        return []

# Main app
def main():
    st.title("📱 Social Media Post Generator")
    if not OPENAI_AVAILABLE:
        st.warning("🔧 **Demo Mode**: OpenAI package not installed. Install with `pip install openai` for AI-generated posts.")
    st.markdown("Convert your blog content into platform-specific social media posts that match your brand tone!")
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Show OpenAI status
        if not OPENAI_AVAILABLE:
            st.error("⚠️ OpenAI package not installed")
            st.markdown("**Demo Mode Active**")
            st.markdown("Install OpenAI package for full functionality:")
            st.code("pip install openai")
            st.markdown("---")
        
        # API Key input
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            help="Enter your OpenAI API key to generate posts" if OPENAI_AVAILABLE else "Install OpenAI package to use this key",
            placeholder="sk-..."
        )
        
        # Platform selection
        platform = st.selectbox(
            "Select Platform",
            ["linkedin", "twitter", "reddit", "instagram", "facebook"]
        )
        
        # Load example posts
        example_posts = load_example_posts()
        
        st.header("📝 Example Posts")
        st.markdown(f"**Current {platform.title()} examples:**")
        
        for i, post in enumerate(example_posts.get(platform, []), 1):
            with st.expander(f"Example {i}"):
                st.write(post)
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📄 Blog Content Input")
        
        # Input methods
        input_method = st.radio(
            "How would you like to input your blog content?",
            ["Paste Text", "Upload File"]
        )
        
        blog_content = ""
        
        if input_method == "Paste Text":
            blog_content = st.text_area(
                "Paste your blog content here:",
                height=300,
                placeholder="Enter your blog post content here..."
            )
        else:
            uploaded_file = st.file_uploader(
                "Upload a text file",
                type=['txt', 'md']
            )
            
            if uploaded_file:
                blog_content = str(uploaded_file.read(), "utf-8")
                st.text_area("File content:", blog_content, height=200, disabled=True)
        
        # Generate button
        generate_disabled = not blog_content or (OPENAI_AVAILABLE and not api_key)
        button_text = "🚀 Generate Posts (Demo Mode)" if not OPENAI_AVAILABLE else "🚀 Generate Posts"
        
        if st.button(button_text, type="primary", disabled=generate_disabled):
            if OPENAI_AVAILABLE and not api_key:
                st.error("Please enter your OpenAI API key in the sidebar")
            elif not blog_content:
                st.error("Please enter some blog content")
            else:
                with st.spinner(f"Generating {platform} posts..."):
                    posts = generate_posts(
                        blog_content, 
                        platform, 
                        api_key if OPENAI_AVAILABLE else "", 
                        example_posts.get(platform, [])
                    )
                    
                    if posts:
                        st.session_state.generated_posts = posts
                        st.success(f"Generated {len(posts)} {platform} posts!")
                    else:
                        st.error("Failed to generate posts. Please try again.")
    
    with col2:
        st.header("📱 Generated Posts")
        
        if st.session_state.generated_posts:
            for i, post in enumerate(st.session_state.generated_posts, 1):
                with st.container():
                    st.subheader(f"Post {i}")
                    st.text_area(
                        f"post_{i}",
                        post,
                        height=150,
                        label_visibility="collapsed",
                        key=f"post_display_{i}"
                    )
                    
                    # Copy button functionality
                    if st.button(f"📋 Copy Post {i}", key=f"copy_{i}"):
                        st.code(post, language=None)
                        st.success(f"Post {i} ready to copy!")
                    
                    st.divider()
        else:
            st.info("Generated posts will appear here after you click 'Generate Posts'")
            
        # Option to regenerate with different tone
        if st.session_state.generated_posts:
            st.header("🔄 Regenerate Options")
            
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("🎲 Generate Variations", help="Generate new variations of the same content"):
                    # Re-trigger generation with the last used inputs
                    st.rerun()
            
            with col_b:
                if st.button("🗑️ Clear Results"):
                    st.session_state.generated_posts = []
                    st.rerun()

    # Footer with tips
    st.markdown("---")
    with st.expander("💡 Tips for Better Results"):
        st.markdown("""
        **For better post generation:**
        - Provide clear, well-structured blog content
        - Make sure your example posts accurately represent your brand voice
        - Try different platforms to see how tone adapts
        - Use the variation feature to get different angles on the same content
        
        **Platform-specific tips:**
        - **LinkedIn**: Focus on professional insights, industry trends, and thought leadership
        - **Twitter**: Keep it concise, use relevant hashtags, add personality with emojis
        - **Reddit**: Be conversational and authentic, avoid overly promotional language
        - **Instagram**: Think visual-first, lifestyle-oriented, engaging captions
        - **Facebook**: Community-focused, longer form content works well
        """)

if __name__ == "__main__":
    main()
                    