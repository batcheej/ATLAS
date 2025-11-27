Product Requirements Document (PRD)
AI-Driven Interactive Training Lesson Generator (AITLG)

Version: 0.1
Author: Eric J. Batchelor
Date: 2025-11-26

1. Executive Summary

The AI-Driven Interactive Training Lesson Generator (AITLG) is a self-contained, locally hosted AI solution that automatically converts raw source documents (.pdf, .doc, .docx, .jpg, .png, .ppt, .pptx) into fully-structured HTML5 interactive training lessons that follow modern instructional systems design (ISD) principles.

The system:

Uses Retrieval Augmented Generation (RAG) to ensure high factual fidelity.

Extracts images from source files and automatically tags, labels, and maps them to appropriate locations in the generated lesson.

Uses locally hosted LLMs (Gemma, gpt-oss) via Ollama for content creation.

Uses locally hosted diffusion models in ComfyUI to generate supplemental images and videos.

Generates H5P-style interactions (quizzes, hotspots, timelines, drag-and-drops, flashcards, branching scenarios, and more).

Makes all instructional design decisions autonomously, including chunking, sequencing, activity design, assessment construction, and placement of media assets.

2. Goals & Objectives
2.1 Primary Goal

Automatically generate a professional, instructionally sound, interactive HTML5 training lesson from arbitrary source documents using fully local AI components.

2.2 Key Objectives

Perform multimodal ingestion and content extraction.

Build a knowledge base from the extracted data using a RAG pipeline.

Perform AI-guided instructional design, including lesson structure, sequencing, and pacing.

Generate H5P-style interactive activities.

Produce HTML5 output containing:

Text

Extracted images

AI-generated images/videos

Interactive widgets

Navigation scaffolding

Embedded assessments

Guarantee that no cloud access or external inference API is required.

3. Scope
In-Scope

Local ingestion of multi-format files

Content extraction, OCR (if needed), image extraction

RAG pipeline creation, indexing, embedding

Local LLM-driven ISD decisions

Autonomous lesson plan generation

HTML5 output with embedded interactions

Local diffusion model image/video generation

Image classification, tagging, and contextual placement

Optional branching narrative logic

Output suitable for LMS or standalone web hosting

xAPI data generation

Out-of-Scope

Cloud-based inference

Manual instructional design intervention

4. Users
Primary Users

Instructional designers

Corporate trainers

Educators

Course developers

Secondary Users

Engineering teams integrating the solution into an LMS

Administrators managing training repositories

5. System Overview
5.1 High-Level Workflow

User uploads source documents

Document processing engine parses files, extracts text, images, tables

Extracted data passed to Indexing & RAG pipeline

Local LLM performs:

Topic analysis

Learning objective construction

Chunking and sequencing

Activity selection

Assessment item generation

Lesson narrative generation

Image engine:

Extracts original images

Tags and labels them

Requests new images/videos from ComfyUI as needed

Lesson assembler creates the HTML5 package with:

H5P-style widgets

Narrative content

Media assets

Gamification elements

Output delivered as a folder containing HTML5 assets.

6. Functional Requirements
6.1 File Ingestion

The system must ingest:

Documents: .pdf, .doc, .docx

Presentations: .ppt, .pptx

Images: .jpg, .png

Optional: .txt, .rtf

Capabilities

OCR for image-based PDFs

Extract metadata (titles, headings, captions, alt-text)

Extract tables, lists, and diagrams

Detect instructional signals (learning objectives, summary sections, headings)

6.2 Content Extraction & Processing
6.2.1 Text Extraction

Parse text into segments with metadata

Detect key topics, subtopics, hierarchies

Identify candidate learning objectives

6.2.2 Image Extraction

Extract all images

Store with metadata (page reference, filename, caption)

Automatically tag images using a local vision model

Use tags to:

Suggest placement in the lesson

Validate relevance

6.2.3 Table Interpretation

Convert tables to JSON

LLM may turn tables into infographics, questions, or summaries

6.3 Retrieval Augmented Generation (RAG)
6.3.1 Indexing

Break extracted content into semantic chunks

Generate local embeddings (e.g., nomic-embed-text or bge-micro via Ollama)

Construct a vector index

Persist index for reuse

6.3.2 Query Engine

The system will use RAG for:

Lesson content generation

Accuracy verification

Generating quizzes and assessments

Validating AI-generated images

6.4 Lesson Design Engine
6.4.1 Autonomous Instructional Design

The LLM must:

Identify primary learning goals

Create a structured lesson outline

Design learning activities

Determine ideal placement for extracted images

Request diffusion model images where needed

Decide on pacing and sequencing

Generate formative assessments throughout

Create summative assessments at the end

No human intervention is required.

6.4.2 Supported H5P-Style Interactions

The solution must be able to generate HTML5 versions of common H5P activities (not actual H5P files unless specified as a future enhancement).

Supported interaction types include, but are not limited to:

Multiple Choice

Fill in the Blanks

Drag and Drop

Hotspots / Image Hotspots

Timelines

Interactive Video (with questions)

Flashcards

Dialog Cards

Course Presentation

Branching Scenario

Memory Game

Summary Activity

Word Search / Crossword

6.5 Media Generation via ComfyUI
6.5.1 Image Generation

When the LLM determines an image is needed:

It generates a prompt

Sends prompt to locally running ComfyUI

Receives generated image

Incorporates image into lesson

6.5.2 Video Generation

The system may request short 3–20 second clips for:

Explainer animations

Narrative transitions

Scenario intros

6.6 HTML5 Lesson Output
6.6.1 Output Structure

Generated output includes:

/index.html — complete training lesson

/assets/images — extracted + generated images

/assets/videos — AI-generated video content

/interactions — JS/CSS for interactive components

/styles — custom CSS

6.6.2 Lesson must include

Title page

Learning objectives

Section-based content

Embedded activities

Narrative text and explanations

Graphics and diagrams

Video content

Knowledge checks

End-of-lesson assessment

Progress tracking elements

6.6.3 Gamification

Points for activities

Badges for progress milestones

Unlockable sections

Optional timers

End-of-lesson certificate generation

7. Non-Functional Requirements
7.1 Local Only

All inference must run locally

No internet access required

7.2 Performance

Process a 50-page PDF in < 5 minutes on consumer hardware

Support real-time progress updates

7.3 Security

All data stored locally

Optional encryption of indexes

7.4 Usability

Simple UI for uploading files

Drag-and-drop upload

Preview final lesson

7.5 Portability

Packaged as a containerized application (Docker or Podman)

Must run on Windows, macOS, and Linux

8. AI Model Requirements
8.1 LLM Requirements

Must run locally in Ollama, options include:

Gemma 2 27B / 9B

GPT-OSS 15B / 32B

Llama 3.1 8B–70B (optional)

LLMs must support:

Instruction following

Structured output

Multimodal reasoning (vision encoder optional)

Code generation for HTML/JS/CSS

8.2 Vision Models

CLIP or SigLIP for image tagging

LLaVA or local VLM for image captioning

8.3 Embeddings

nomic-embed-text

bge-base-en

mxbai-embed

8.4 Diffusion Models

Must run locally in ComfyUI:

Stable Diffusion 1.5

SDXL

Video diffusion workflow support

9. System Architecture

Modules:

Document Ingestor

Content Extractor

Image Extraction & Tagger

RAG Pipeline

Instructional Design Engine (LLM)

Media Generator (ComfyUI)

HTML5 Lesson Builder

Gamification Engine

Orchestration & Logging Layer

Local Storage & Asset Manager

Communication via local APIs:

Ollama API

ComfyUI API

10. Risks & Mitigations
Risk	Mitigation
Misinterpreting source material	Multi-pass RAG validation
Image placement errors	Vision model tagging + LLM contextual checks
Performance constraints	Enable quantized models
Instructionally poor sequencing	Use established ISD heuristics baked into prompts
Diffusion model inappropriate outputs	Use safety-checking workflow
11. Success Criteria

A solution is successful if:

It generates a complete interactive lesson with zero human authoring.

Output quality meets standards for professional e-learning.

All content remains local and secure.

H5P-like interactivity is functional and engaging.

All extracted and generated media are contextually correct.

12. Future Enhancements

LMS upload automation

Voice-over narration (local TTS)

In-lesson adaptive branching based on learner performance