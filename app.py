import streamlit as st
import google.generativeai as genai
from io import BytesIO
from datetime import datetime

# ===== PAGE CONFIGURATION =====
st.set_page_config(
    page_title="AI Text Summarizer",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ===== CUSTOM CSS STYLING =====
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 40px 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
    }
    .main-header h1 {
        font-size: 48px;
        margin: 0;
        font-weight: 700;
    }
    .main-header p {
        font-size: 18px;
        margin: 10px 0 0 0;
        opacity: 0.9;
    }
    .settings-box {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #667eea;
    }
    .input-section {
        background-color: #ffffff;
        padding: 25px;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    .summary-section {
        background-color: #f0f4ff;
        padding: 25px;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin-top: 30px;
    }
    .download-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 40px;
        border-radius: 10px;
        color: white;
        margin-top: 40px;
    }
    .download-title {
        font-size: 28px;
        font-weight: 700;
        margin-bottom: 10px;
    }
    .download-subtitle {
        font-size: 16px;
        opacity: 0.9;
        margin-bottom: 30px;
    }
    </style>
""", unsafe_allow_html=True)

# ===== HEADER =====
st.markdown("""
    <div class="main-header">
        <h1>✨ AI Text Summarizer</h1>
        <p>Powered by Google Gemini AI | Transform lengthy content into concise summaries</p>
    </div>
""", unsafe_allow_html=True)

# ===== MAIN LAYOUT (Left: Settings, Right: Content) =====
col1, col2 = st.columns([1, 3], gap="medium")

# ===== LEFT COLUMN: SETTINGS =====
with col1:
    st.markdown('<div class="settings-box">', unsafe_allow_html=True)
    st.subheader("⚙️ Settings")
    
    api_key = st.text_input(
        "Google API Key",
        type="password",
        key="api_key_input",
        help="Get your free API key from aistudio.google.com"
    )
    
    if api_key:
        st.success("✅ API Key Ready")
    else:
        st.info("ℹ️ Enter your API key to get started")
    
    st.divider()
    
    st.write("**Summary Length**")
    summary_length = st.select_slider(
        "Sentences:",
        options=[2, 3, 4, 5, 6],
        value=3,
        key="length_slider"
    )
    st.markdown('</div>', unsafe_allow_html=True)

# ===== RIGHT COLUMN: INPUT SECTION =====
with col2:
    st.markdown('<div class="input-section">', unsafe_allow_html=True)
    st.subheader("📝 What would you like to summarize?")
    
    tab1, tab2 = st.tabs(["📋 Paste Text", "📁 Upload Files"])
    
    with tab1:
        user_text = st.text_area(
            "Paste your text here",
            height=280,
            key="text_input",
            placeholder="Paste your article, document, or any text you want summarized..."
        )
    
    with tab2:
        uploaded_files = st.file_uploader(
            "Choose files (max 5)",
            type=["txt", "pdf"],
            accept_multiple_files=True,
            key="file_uploader",
            help="Upload text or PDF files for summarization"
        )
        
        if uploaded_files:
            if len(uploaded_files) > 5:
                st.error("⚠️ Maximum 5 files allowed. Please remove some files.")
                uploaded_files = uploaded_files[:5]
            else:
                st.success(f"✅ {len(uploaded_files)} file(s) ready to summarize")
    
    st.markdown('</div>', unsafe_allow_html=True)

# ===== SUMMARIZATION MODE SELECTION =====
st.markdown('<div class="input-section">', unsafe_allow_html=True)
st.subheader("🎯 Summarization Mode")
st.write("Choose how you want the content summarized:")

summarization_mode = st.radio(
    "Select one mode:",
    options=[
        "📚 Generic Summary",
        "👨‍🏫 Teacher Mode",
        "💼 FAANG AI PM Mode"
    ],
    horizontal=True,
    key="summarization_mode"
)

# Show description based on selected mode
if "Generic" in summarization_mode:
    st.caption("✓ Clear, concise overview of main points")
elif "Teacher" in summarization_mode:
    st.caption("✓ Simple words + relatable examples included")
else:  # PM Mode
    st.caption("✓ PM perspective + real examples + interview prep")

st.markdown('</div>', unsafe_allow_html=True)

# ===== SUMMARIZE BUTTON =====
col_spacer, col_button = st.columns([5, 1])
with col_button:
    summarize_clicked = st.button("🚀 Go", use_container_width=True, type="primary")

# ===== MAP SELECTED MODE =====
selected_modes = []
if "Generic" in summarization_mode:
    selected_modes.append("generic")
elif "Teacher" in summarization_mode:
    selected_modes.append("teacher")
elif "PM" in summarization_mode:
    selected_modes.append("pm")

# ===== PROCESS SUMMARIZATION =====
if summarize_clicked:
    if not api_key:
        st.error("❌ Please enter your Google API Key first!")
        st.stop()
    
    if not selected_modes:
        st.error("❌ Please select at least one summarization mode!")
        st.stop()
    
    summaries = []
    
    # Determine what to summarize
    source_text = user_text if user_text else None
    source_files = uploaded_files if uploaded_files else None
    
    if not source_text and not source_files:
        st.error("❌ Please either paste text or upload files to summarize!")
        st.stop()
    
    # Prepare contents to summarize
    contents_to_summarize = []
    
    if source_text:
        contents_to_summarize.append({"content": source_text, "name": "Pasted Text"})
    
    if source_files:
        for file in source_files:
            try:
                file_content = file.read().decode('utf-8', errors='ignore')
                contents_to_summarize.append({"content": file_content, "name": file.name})
            except Exception as e:
                st.warning(f"Could not read {file.name}: {str(e)}")
    
    # ===== GENERATE SUMMARIES =====
    with st.spinner(f"✨ Generating summary..."):
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.5-flash')
            
            for content_item in contents_to_summarize:
                content = content_item["content"]
                source_name = content_item["name"]
                
                # GENERIC MODE
                if "generic" in selected_modes:
                    prompt_generic = f"""Please provide a clear and concise summary of the following text in {summary_length} sentences. 
Focus on the main points and key takeaways. Be objective and neutral.

Text:
{content}

Summary:"""
                    
                    response = model.generate_content(prompt_generic)
                    summaries.append({
                        "title": f"📚 Generic Summary - {source_name}",
                        "content": response.text,
                        "mode": "generic"
                    })
                
                # TEACHER MODE
                if "teacher" in selected_modes:
                    prompt_teacher = f"""You are an experienced teacher explaining this content to students who have no prior knowledge.

Instructions:
1. Summarize the content in simple, easy-to-understand language
2. Use {summary_length} sentences maximum for the summary
3. Include 2-3 real-world examples or analogies that make it easy to understand
4. Avoid technical jargon - use everyday words instead
5. Make it engaging and relatable

Text:
{content}

Summary with Examples:"""
                    
                    response = model.generate_content(prompt_teacher)
                    summaries.append({
                        "title": f"👨‍🏫 Teacher's Explanation - {source_name}",
                        "content": response.text,
                        "mode": "teacher"
                    })
                
                # FAANG AI PM MODE
                if "pm" in selected_modes:
                    prompt_pm = f"""You are a Senior AI Product Manager at a FAANG company (Google, Apple, Meta, Amazon, Netflix). 
Your task is to summarize this content from a PM perspective and help someone prepare for FAANG AI PM interviews.

Instructions:
1. Summarize the content in {summary_length} sentences using simple language
2. Include 2-3 real-world business examples (from tech/finance/healthcare) showing how this applies in production
3. Highlight product management implications and tradeoffs
4. After the summary, provide 3-4 interview Q&A pairs that a FAANG company might ask about this topic

Format your response as:
**SUMMARY:**
[Your summary here]

**REAL-WORLD EXAMPLES:**
[2-3 business examples]

**EXPECTED FAANG INTERVIEW QUESTIONS:**
Q1: [Question]
A1: [Answer - explain like you're in an interview]

Q2: [Question]
A2: [Answer]

Q3: [Question]
A3: [Answer]

Q4: [Question]
A4: [Answer]

Text to analyze:
{content}"""
                    
                    response = model.generate_content(prompt_pm)
                    summaries.append({
                        "title": f"💼 FAANG AI PM Analysis - {source_name}",
                        "content": response.text,
                        "mode": "pm"
                    })
        
        except Exception as e:
            st.error(f"❌ Error generating summaries: {str(e)}")
            st.stop()
    
    # ===== DISPLAY SUMMARIES =====
    if summaries:
        st.markdown('<div class="summary-section">', unsafe_allow_html=True)
        st.subheader("📊 Summary Results")
        
        all_summaries_text = ""
        
        for summary in summaries:
            st.write(f"### {summary['title']}")
            st.write(summary['content'])
            st.divider()
            all_summaries_text += f"{summary['title']}\n{summary['content']}\n\n"
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # ===== DOWNLOAD SECTION =====
        st.markdown("""
            <div class="download-container">
                <div class="download-title">📄 Export Summary Report</div>
                <div class="download-subtitle">Select your preferred format and download all summaries</div>
            </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3, gap="medium")
        
        # ===== PDF DOWNLOAD =====
        with col1:
            st.markdown("### 📕 PDF Format")
            st.write("Professional PDF document with formatting")
            if st.button("Download as PDF", use_container_width=True, key="btn_pdf"):
                try:
                    from reportlab.lib.pagesizes import letter
                    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
                    from reportlab.lib import colors
                    
                    pdf_buffer = BytesIO()
                    doc = SimpleDocTemplate(pdf_buffer, pagesize=letter, topMargin=50, bottomMargin=50)
                    elements = []
                    styles = getSampleStyleSheet()
                    
                    title_style = ParagraphStyle(
                        'CustomTitle',
                        parent=styles['Heading1'],
                        fontSize=26,
                        textColor=colors.HexColor('#667eea'),
                        spaceAfter=10,
                        alignment=1,
                        fontName='Helvetica-Bold'
                    )
                    subtitle_style = ParagraphStyle(
                        'CustomSubtitle',
                        parent=styles['Normal'],
                        fontSize=11,
                        textColor=colors.HexColor('#666666'),
                        spaceAfter=30,
                        alignment=1,
                        fontName='Helvetica'
                    )
                    heading_style = ParagraphStyle(
                        'CustomHeading',
                        parent=styles['Heading2'],
                        fontSize=14,
                        textColor=colors.HexColor('#667eea'),
                        spaceAfter=12,
                        spaceBefore=12,
                        fontName='Helvetica-Bold'
                    )
                    
                    elements.append(Paragraph("AI TEXT SUMMARIZATION REPORT", title_style))
                    elements.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}", subtitle_style))
                    elements.append(Spacer(1, 0.3))
                    
                    for summary in summaries:
                        elements.append(Paragraph(summary['title'], heading_style))
                        elements.append(Paragraph(summary['content'], styles['Normal']))
                        elements.append(Spacer(1, 0.4))
                    
                    elements.append(Spacer(1, 0.5))
                    footer_style = ParagraphStyle(
                        'Footer',
                        parent=styles['Normal'],
                        fontSize=9,
                        textColor=colors.HexColor('#999999'),
                        alignment=1
                    )
                    elements.append(Paragraph("This document was generated by AI Text Summarizer", footer_style))
                    
                    doc.build(elements)
                    pdf_buffer.seek(0)
                    
                    st.download_button(
                        label="✓ Download PDF",
                        data=pdf_buffer,
                        file_name=f"Summary_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf",
                        key="pdf_download_btn"
                    )
                    st.success("✅ PDF generated successfully!")
                except ImportError:
                    st.error("⚠️ PDF library not available. Please use Word or Text format.")
        
        # ===== WORD DOWNLOAD =====
        with col2:
            st.markdown("### 📘 Word Format")
            st.write("Editable Microsoft Word document")
            if st.button("Download as Word", use_container_width=True, key="btn_word"):
                try:
                    from docx import Document
                    from docx.shared import Pt, RGBColor
                    from docx.enum.text import WD_ALIGN_PARAGRAPH
                    
                    doc = Document()
                    
                    title = doc.add_heading("AI TEXT SUMMARIZATION REPORT", 0)
                    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    
                    date_para = doc.add_paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}")
                    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    date_run = date_para.runs[0]
                    date_run.font.size = Pt(11)
                    date_run.font.color.rgb = RGBColor(100, 100, 100)
                    
                    doc.add_paragraph()
                    
                    for summary in summaries:
                        doc.add_heading(summary['title'], level=2)
                        doc.add_paragraph(summary['content'])
                        doc.add_paragraph()
                    
                    doc.add_paragraph()
                    footer = doc.add_paragraph("This document was generated by AI Text Summarizer")
                    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    footer_run = footer.runs[0]
                    footer_run.font.size = Pt(9)
                    footer_run.font.color.rgb = RGBColor(150, 150, 150)
                    
                    word_buffer = BytesIO()
                    doc.save(word_buffer)
                    word_buffer.seek(0)
                    
                    st.download_button(
                        label="✓ Download Word",
                        data=word_buffer,
                        file_name=f"Summary_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        key="word_download_btn"
                    )
                    st.success("✅ Word document generated successfully!")
                except ImportError:
                    st.error("⚠️ Word library not available. Please use PDF or Text format.")
        
        # ===== TEXT DOWNLOAD =====
        with col3:
            st.markdown("### 📄 Text Format")
            st.write("Plain text file for universal compatibility")
            if st.button("Download as Text", use_container_width=True, key="btn_text"):
                text_content = "AI TEXT SUMMARIZATION REPORT\n"
                text_content += f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}\n"
                text_content += "=" * 80 + "\n\n"
                
                for summary in summaries:
                    text_content += f"{summary['title']}\n"
                    text_content += "-" * 80 + "\n"
                    text_content += f"{summary['content']}\n\n"
                
                text_content += "=" * 80 + "\n"
                text_content += "This document was generated by AI Text Summarizer\n"
                
                text_buffer = BytesIO()
                text_buffer.write(text_content.encode('utf-8'))
                text_buffer.seek(0)
                
                st.download_button(
                    label="✓ Download Text",
                    data=text_buffer,
                    file_name=f"Summary_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                    key="text_download_btn"
                )
                st.success("✅ Text file generated successfully!")