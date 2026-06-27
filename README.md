# DecodeLabs Internship Projects

A collection of four self-contained Python projects covering rule-based
conversational AI, supervised machine learning, similarity-based
recommendation, and an image-to-text recognition pipeline. Each script runs
independently from the command line.

## Contents


 `project1.py` : AXON Chatbot -> Rule-based intent matching, no external libraries 
 `project2.py` : Wine Quality Classification -> scikit-learn model comparison 
 `project3.py` : Course Recommendation Engine -> Weighted tag-overlap similarity 
 `project4.py` : Image OCR Pipeline -> OpenCV preprocessing + Tesseract OCR 

## Requirements

- Python 3.10 or newer.
- A console that supports UTF-8 output. The scripts that print box-drawing
  characters reconfigure standard output to UTF-8 automatically.

Install the third-party dependencies (only Projects 2 and 4 need them):

```
pip install numpy pandas matplotlib seaborn scikit-learn opencv-python pytesseract
```

Project 4 also requires the Tesseract OCR engine installed separately and
available on the system PATH:
https://github.com/tesseract-ocr/tesseract

## Project 1: AXON Chatbot

A terminal chatbot that classifies user input into intents (greetings, time
and date, jokes, motivation, arithmetic, and more) using whole-word keyword
matching. Arithmetic requests are parsed and evaluated through a restricted
abstract syntax tree, so no arbitrary code can run. The bot can also learn and
reuse the user's name during a session.

```
python project1.py
```

Type `help` to list capabilities and `bye` or `exit` to leave.

## Project 2: Wine Quality Classification

Loads `WineQT.csv`, groups the quality scores into low, medium, and high
classes, then trains and compares three pipelines (K-Nearest Neighbors,
Decision Tree, Logistic Regression), each with feature scaling. Because the
classes are imbalanced, the tree and logistic models use balanced class
weights and models are ranked by macro F1 rather than raw accuracy. Confusion
matrices, an accuracy comparison chart, and a correlation heatmap are written
to `wine_output/`.

```
python project2.py
python project2.py --interactive
```

The `--interactive` flag prompts for a custom sample to classify.

## Project 3: Course Recommendation Engine

Holds a catalogue of 30 courses and recommends the best matches for a set of
user interests. Similarity combines tag overlap (including multi-word tags such
as "machine learning") with category and title bonuses. Results can be rated,
and a short session summary reports the average match and rating.

```
python project3.py
```

## Project 4: Image OCR Pipeline

Reads one or more images, preprocesses them (greyscale, blur, Otsu threshold,
morphological close, and skew correction), runs Tesseract OCR, and filters
words by confidence. For each image it saves the extracted text, a performance
report, a confidence-annotated image, and a preprocessing-stage comparison
image to `ocr_output/`.

```
python project4.py path/to/image.png
python project4.py
```

With no arguments the script enters interactive mode and asks for image paths.
Supported formats: PNG, JPG, JPEG, BMP, TIFF, and WEBP.

## Repository Layout

```
project1.py        Chatbot
project2.py        Wine quality classifier
project3.py        Course recommender
project4.py        OCR pipeline
WineQT.csv         Dataset for Project 2
test2.png          Sample image for Project 4
wine_output/       Generated plots from Project 2
ocr_output/        Generated OCR results from Project 4
```
