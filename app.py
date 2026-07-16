
        filename TEXT NOT NULL,
        file_type TEXT NOT NULL,
        spectrogram_frequency TEXT,
        metadata_info TEXT,
        prediction TEXT NOT NULL,
        confidence_score REAL NOT NULL,
        analysis_details TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    # users table for authentication
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    conn.commit()
    conn.close()

def save_to_database(filename, file_type, prediction, confidence_score, analysis_details, 
                    spectrogram_freq=None, metadata_info=None):
    """Save analysis results to database"""
    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute('''INSERT INTO content_analysis 
                    (filename, file_type, spectrogram_frequency, metadata_info, prediction, 
                     confidence_score, analysis_details)
                    VALUES (?, ?, ?, ?, ?, ?, ?)''',
                 (filename, file_type, spectrogram_freq or '', metadata_info or '', 
                  prediction, confidence_score, analysis_details))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Database save error: {e}")
        return False

# --- authentication helpers ------------------------------------------------

def get_db_connection():
    """Return a sqlite connection with row factory"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_user(name, email, password_hash):
    """Insert a new user into the database"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
              (name, email, password_hash))
    conn.commit()
    conn.close()


def get_user_by_email(email):
    """Retrieve a user row by email"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = c.fetchone()
    conn.close()
    return user


# --- authentication routes --------------------------------------------------

from werkzeug.security import generate_password_hash, check_password_hash


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    error = None
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('passwofrom flask import Flask, render_template, request, redirect, url_for, session, jsonify
import os
import re
import cv2
import numpy as np
from werkzeug.utils import secure_filename
import sqlite3
import librosa
import librosa.display
from PIL import Image
from PIL.ExifTags import TAGS
import requests
import yt_dlp
import matplotlib.pyplot as plt
from datetime import datetime
import io
import base64
from scipy import signal
from scipy.fft import fft
import soundfile as sf
import json
import tempfile
import subprocess

app = Flask(__name__)
app.secret_key = 'truthlens_secret_key_2024'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Ensure upload folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'spectrograms'), exist_ok=True)

DATABASE = 'content_analysis.db'

def init_db():
    """Initialize SQLite database with analysis and users tables"""
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    # content analysis history table
    c.execute('''CREATE TABLE IF NOT EXISTS content_analysis (
        id INTEGER PRIMARY KEY AUTOINCREMENT,rd', '')
        confirm = request.form.get('confirm_password', '')

        # basic validation
        if not name or not email or not password:
            error = 'All fields are required.'
        elif not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            error = 'Please enter a valid email address.'
        elif len(password) < 6:
            error = 'Password must be at least 6 characters long.'
        elif password != confirm:
            error = 'Passwords do not match.'
        else:
            existing = get_user_by_email(email)
            if existing:
                error = 'An account with that email already exists.'
            else:
                pw_hash = generate_password_hash(password)
                create_user(name, email, pw_hash)
                return redirect(url_for('login'))
    return render_template('signup.html', error=error)


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        if not email or not password:
            error = 'Email and password are required.'
        else:
            user = get_user_by_email(email)
            if user and check_password_hash(user['password_hash'], password):
                session.clear()
                session['user_id'] = user['id']
                session['user_name'] = user['name']
                session['user_email'] = user['email']
                session['user_role'] = 'AI Analyst'  # default role
                return redirect(url_for('dashboard'))
            else:
                error = 'Invalid email or password.'
    return render_template('login.html', error=error)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/dashboard')
def dashboard():
    # require authentication
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # render profile-like dashboard
    return render_template(
        'profile.html',
        user_name=session.get('user_name'),
        user_email=session.get('user_email', ''),
        user_role=session.get('user_role', 'AI Analyst'),
        profile_image_url=session.get('profile_image_url', '')
    )

def extract_metadata(filepath):
    """Extract metadata from image or video"""
    try:
        ext = os.path.splitext(filepath)[1].lower()
        metadata = {}
        
        if ext in ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp']:
            img = Image.open(filepath)
            metadata['format'] = img.format
            metadata['size'] = img.size
            metadata['mode'] = img.mode
            
            # Try to extract EXIF data
            try:
                exif_data = img.getexif()
                if exif_data:
                    metadata['exif_found'] = True
                    metadata['exif_count'] = len(exif_data)
            except:
                metadata['exif_found'] = False
                
        elif ext in ['.mp4', '.avi', '.mov', '.flv', '.mkv', '.webm']:
            cap = cv2.VideoCapture(filepath)
            if cap.isOpened():
                metadata['frame_count'] = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                metadata['fps'] = int(cap.get(cv2.CAP_PROP_FPS))
                metadata['width'] = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                metadata['height'] = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                cap.release()
        
        return str(metadata)
    except Exception as e:
        return f"Error extracting metadata: {e}"

def generate_mel_spectrogram(audio_path):
    """Generate Mel Spectrogram from audio file"""
    try:
        y, sr = librosa.load(audio_path, sr=22050)
        S = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)
        S_db = librosa.power_to_db(S, ref=np.max)
        
        # Create visualization
        plt.figure(figsize=(12, 8))
        librosa.display.specshow(S_db, sr=sr, hop_length=512, x_axis='time', y_axis='mel', cmap='magma')
        plt.colorbar(format='%+2.0f dB')
        plt.title('Mel Spectrogram')
        plt.tight_layout()
        
        # Save to bytes
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=100)
        img_buffer.seek(0)
        plt.close()
        
        # Save spectrogram file
        spectrogram_path = os.path.join(app.config['UPLOAD_FOLDER'], 'spectrograms', 
                                       f"spec_{datetime.now().timestamp()}.png")
        with open(spectrogram_path, 'wb') as f:
            f.write(img_buffer.getvalue())
        
        return base64.b64encode(img_buffer.getvalue()).decode(), f"{sr} Hz"
    
    except Exception as e:
        return None, str(e)

def analyze_audio_deep(filepath):
    """Advanced audio analysis with speaker diarization and voice separation"""
    try:
        y, sr = librosa.load(filepath, sr=22050, mono=True)
        
        if len(y) == 0:
            return 'UNKNOWN', 50, ['Audio file is empty'], {}, 'audio'
        
        duration = librosa.get_duration(y=y, sr=sr)
        
        if duration < 0.5:
            return 'UNKNOWN', 50, ['Audio file is too short'], {}, 'audio'
        
        reasons = []
        confidence_score = 50
        details = {}
        
        # Perform speaker diarization
        diarization = perform_speaker_diarization(filepath)
        num_speakers = diarization.get('num_speakers', 1)
        details['speaker_diarization'] = diarization
        
        # Separate voices if multiple speakers detected
        speakers_data = []
        if num_speakers > 1:
            separated = separate_voices_by_speaker(filepath, num_speakers)
            if separated:
                speakers_data = separated
                reasons.append(f'🎙️ Multiple speakers detected: {num_speakers} distinct voices')
                confidence_score += 15
        
        # Extract advanced features
        advanced_features = extract_advanced_audio_features(filepath)
        details['advanced_features'] = advanced_features
        
        # Analyze main audio
        spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        cent_mean = np.mean(spectral_centroid)
        cent_std = np.std(spectral_centroid)
        details['spectral_centroid_mean'] = float(cent_mean)
        details['spectral_centroid_std'] = float(cent_std)
        
        if 1000 < cent_mean < 8000:
            reasons.append(f'✓ Natural spectral distribution (centroid: {cent_mean:.0f} Hz)')
            confidence_score += 12
        else:
            reasons.append(f'⚠ Unusual spectral distribution detected')
        
        # Zero Crossing Rate
        zcr = librosa.feature.zero_crossing_rate(y)[0]
        zcr_mean = np.mean(zcr)
        details['zero_crossing_rate'] = float(zcr_mean)
        
        if 0.05 < zcr_mean < 0.3:
            reasons.append(f'✓ Natural zero-crossing patterns')
            confidence_score += 12
        
        # MFCC Analysis
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        mfcc_mean = np.mean(mfcc)
        mfcc_std = np.std(mfcc)
        mfcc_range = np.ptp(mfcc)
        details['mfcc_mean'] = float(mfcc_mean)
        details['mfcc_std'] = float(mfcc_std)
        details['mfcc_range'] = float(mfcc_range)
        
        if mfcc_std > 5:
            reasons.append(f'✓ Rich MFCC variation detected')
            confidence_score += 10
        
        # Chroma Features (Pitch content)
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        chroma_mean = np.mean(chroma)
        details['chroma_mean'] = float(chroma_mean)
        
        if chroma_mean > 0.3:
            reasons.append(f'✓ Strong harmonic content detected')
            confidence_score += 10
        
        # RMS Energy (Amplitude variations)
        rms = librosa.feature.rms(y=y)[0]
        rms_mean = np.mean(rms)
        rms_std = np.std(rms)
        details['rms_energy_mean'] = float(rms_mean)
        details['rms_energy_std'] = float(rms_std)
        
        if rms_std > 0.02:
            reasons.append(f'✓ Natural energy fluctuations present')
            confidence_score += 10
        
        # Spectral Rolloff & Bandwidth
        rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        rolloff_mean = np.mean(rolloff)
        bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
        bandwidth_mean = np.mean(bandwidth)
        details['spectral_rolloff'] = float(rolloff_mean)
        details['spectral_bandwidth'] = float(bandwidth_mean)
        
        if bandwidth_mean > 2000:
            reasons.append(f'✓ Wide bandwidth suggests natural source')
            confidence_score += 8
        
        # Spectral Contrast (Distinctive peaks in power spectrum)
        contrast = librosa.feature.spectral_contrast(y=y, sr=sr)
        contrast_mean = np.mean(contrast)
        details['spectral_contrast'] = float(contrast_mean)
        
        # Speaker-specific analysis
        if speakers_data:
            for speaker_info in speakers_data:
                speaker_id = speaker_info['speaker_id']
                speaker_audio = speaker_info['audio']
                
                # Extract features for each speaker
                speaker_features = extract_advanced_audio_features(speaker_audio, sr)
                details[f'speaker_{speaker_id}_features'] = speaker_features
        
        # Add duration info
        details['duration'] = float(duration)
        details['total_speakers'] = int(num_speakers)
        reasons.append(f'✓ Audio duration: {duration:.2f}s analyzed with {num_speakers} speaker(s)')
        
        # Final decision
        if confidence_score > 72:
            result = 'REAL'
            final_confidence = min(95, confidence_score)
        elif confidence_score > 50:
            result = 'REAL'
            final_confidence = min(85, confidence_score)
        else:
            result = 'AI GENERATED'
            final_confidence = abs(100 - confidence_score)
        
        return result, final_confidence, reasons, details, 'audio'
    
    except Exception as e:
        return 'UNKNOWN', 50, [f'Audio analysis error: {str(e)}'], {}, 'audio'

def download_youtube_video(url):
    """Download a YouTube video using yt-dlp into uploads folder"""
    try:
        dest_dir = app.config['UPLOAD_FOLDER']
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best',
            'outtmpl': os.path.join(dest_dir, '%(id)s.%(ext)s'),
            'merge_output_format': 'mp4',
            'quiet': True,
            'noplaylist': True,
            'ignoreerrors': False,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if info is None:
                return None, 'Failed to extract info'
            filename = ydl.prepare_filename(info)
            # ensure path existence
            if not os.path.exists(filename) and 'ext' in info:
                filename = os.path.splitext(filename)[0] + '.' + info.get('ext', 'mp4')
            if os.path.exists(filename):
                return filename, os.path.basename(filename)
            else:
                return None, 'Download completed but file not found'
    except Exception as e:
        return None, str(e)


def download_file_from_url(url):
    """Download file from URL (uses requests or yt-dlp for YouTube)"""
    # handle YouTube special case
    if any(domain in url for domain in ['youtube.com', 'youtu.be']):
        return download_youtube_video(url)
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # Generate safe filename
        filename = secure_filename(url.split('/')[-1] or 'download')
        if not filename or len(filename) < 3:
            filename = f"download_{datetime.now().timestamp()}"
        
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        return filepath, filename
    
    except Exception as e:
        return None, str(e)

def extract_audio_from_video(video_path):
    """Extract audio from video file using FFmpeg"""
    try:
        audio_path = os.path.join(app.config['UPLOAD_FOLDER'], 
                                 f"audio_{datetime.now().timestamp()}.wav")
        
        # Use FFmpeg to extract audio
        cmd = f'ffmpeg -i "{video_path}" -q:a 9 -n "{audio_path}" 2>nul'
        os.system(cmd)
        
        if os.path.exists(audio_path):
            return audio_path
        return None
    except Exception as e:
        print(f"Audio extraction error: {e}")
        return None

def perform_speaker_diarization(audio_path):
    """Perform speaker diarization to identify different speakers"""
    try:
        # Load audio
        y, sr = librosa.load(audio_path, sr=16000, mono=True)
        
        # Simple speaker diarization using spectral clustering
        # Extract features every 25ms
        frame_length = int(sr * 0.025)
        hop_length = int(sr * 0.010)
        
        # Get MFCCs for diarization
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13, 
                                     n_fft=2048, hop_length=hop_length)
        
        # Calculate zero crossing rate and spectral centroid for speaker separation
        zcr = librosa.feature.zero_crossing_rate(y, frame_length=frame_length, 
                                                 hop_length=hop_length)[0]
        centroid = librosa.feature.spectral_centroid(y=y, sr=sr, 
                                                      hop_length=hop_length)[0]
        
        # Simple clustering based on spectral features
        features = np.vstack([
            mfcc.mean(axis=1),  # Mean of each MFCC coefficient
            zcr.mean(),
            centroid.mean()
        ])
        
        # Detect speech regions
        S = librosa.feature.melspectrogram(y=y, sr=sr, hop_length=hop_length)
        S_db = librosa.power_to_db(S, ref=np.max)
        energy = np.mean(S_db, axis=0)
        threshold = np.percentile(energy, 30)
        speech_frames = energy > threshold
        
        # Simple single/multiple speaker detection
        voiced_frames = np.sum(speech_frames)
        total_frames = len(speech_frames)
        speech_percentage = (voiced_frames / total_frames) * 100
        
        # If significant energy variations, likely multiple speakers
        energy_var = np.var(energy[speech_frames]) if voiced_frames > 0 else 0
        
        num_speakers = 1
        if energy_var > np.mean(energy[speech_frames]) * 0.5 if voiced_frames > 0 else False:
            num_speakers = 2  # Likely 2+ speakers
        elif energy_var > np.mean(energy[speech_frames]) * 0.3:
            num_speakers = 2
        
        return {
            'num_speakers': num_speakers,
            'speech_percentage': float(speech_percentage),
            'energy_variance': float(energy_var),
            'voiced_frames': int(voiced_frames),
            'total_frames': int(total_frames)
        }
    
    except Exception as e:
        print(f"Diarization error: {e}")
        return {'num_speakers': 1, 'speech_percentage': 0, 'error': str(e)}

def separate_voices_by_speaker(audio_path, num_speakers=2):
    """Separate audio into individual speaker tracks using spectral decomposition"""
    try:
        y, sr = librosa.load(audio_path, sr=16000, mono=True)
        duration = librosa.get_duration(y=y, sr=sr)
        
        # Get STFT for time-frequency analysis
        D = librosa.stft(y)
        magnitude = np.abs(D)
        phase = np.angle(D)
        
        # Use spectral centroid and bandwidth to separate speakers
        centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
        
        # Divide frequency bands based on centroid
        speakers = []
        freq_bins = magnitude.shape[0]
        
        for speaker_id in range(min(num_speakers, 2)):
            # Create frequency masks for different speakers
            if num_speakers == 1:
                speaker_mag = magnitude.copy()
            else:
                # Split spectrum: lower frequencies for speaker 1, higher for speaker 2
                freq_split = freq_bins // 2
                if speaker_id == 0:
                    mask = np.ones_like(magnitude)
                    mask[freq_split:, :] *= 0.3  # Attenuate high frequencies
                else:
                    mask = np.ones_like(magnitude)
                    mask[:freq_split, :] *= 0.3  # Attenuate low frequencies
                
                speaker_mag = magnitude * mask
            
            # Reconstruct audio
            S = speaker_mag * np.exp(1j * phase)
            speaker_audio = librosa.istft(S)
            
            # Normalize
            if np.max(np.abs(speaker_audio)) > 0:
                speaker_audio = speaker_audio / np.max(np.abs(speaker_audio)) * 0.9
            
            speakers.append({
                'speaker_id': speaker_id + 1,
                'audio': speaker_audio,
                'sr': sr
            })
        
        return speakers
    
    except Exception as e:
        print(f"Voice separation error: {e}")
        return None

def generate_advanced_mel_spectrogram(audio_data, sr, speaker_id=None):
    """Generate advanced Mel Spectrogram with multiple views"""
    try:
        if isinstance(audio_data, str):  # File path
            y, sr = librosa.load(audio_data, sr=sr or 22050)
        else:  # Audio array
            y = audio_data
            sr = sr or 22050
        
        # Generate multiple spectrograms
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.patch.set_facecolor('#0B0F2B')
        
        # 1. Mel Spectrogram
        S_mel = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)
        S_mel_db = librosa.power_to_db(S_mel, ref=np.max)
        
        im1 = axes[0, 0].imshow(S_mel_db, aspect='auto', origin='lower', cmap='magma')
        axes[0, 0].set_title(f'Mel Spectrogram{"" if speaker_id is None else f" - Speaker {speaker_id}"}', 
                            color='white', fontweight='bold')
        axes[0, 0].set_ylabel('Mel Frequency', color='white')
        axes[0, 0].tick_params(colors='white')
        
        # 2. Chromagram (pitch classes)
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        im2 = axes[0, 1].imshow(chroma, aspect='auto', origin='lower', cmap='viridis')
        axes[0, 1].set_title('Chromagram (Pitch)', color='white', fontweight='bold')
        axes[0, 1].set_ylabel('Pitch Class', color='white')
        axes[0, 1].tick_params(colors='white')
        
        # 3. MFCC
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        mfcc_db = librosa.power_to_db(mfcc, ref=np.max)
        im3 = axes[1, 0].imshow(mfcc_db, aspect='auto', origin='lower', cmap='coolwarm')
        axes[1, 0].set_title('MFCC Coefficients', color='white', fontweight='bold')
        axes[1, 0].set_ylabel('MFCC Coeff', color='white')
        axes[1, 0].tick_params(colors='white')
        
        # 4. Spectrogram (Linear)
        D = librosa.stft(y)
        S_db = librosa.power_to_db(np.abs(D), ref=np.max)
        im4 = axes[1, 1].imshow(S_db, aspect='auto', origin='lower', cmap='plasma')
        axes[1, 1].set_title('Linear Spectrogram', color='white', fontweight='bold')
        axes[1, 1].set_ylabel('Frequency (Hz)', color='white')
        axes[1, 1].tick_params(colors='white')
        
        # Add colorbars
        plt.colorbar(im1, ax=axes[0, 0], label='dB')
        plt.colorbar(im2, ax=axes[0, 1], label='Intensity')
        plt.colorbar(im3, ax=axes[1, 0], label='dB')
        plt.colorbar(im4, ax=axes[1, 1], label='dB')
        
        plt.suptitle(f'Advanced Audio Analysis', color='white', fontsize=14, fontweight='bold', y=0.995)
        plt.tight_layout()
        
        # Save to bytes
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', bbox_inches='tight', dpi=100, facecolor='#0B0F2B')
        img_buffer.seek(0)
        plt.close()
        
        return base64.b64encode(img_buffer.getvalue()).decode()
    
    except Exception as e:
        print(f"Spectrogram generation error: {e}")
        return None

def extract_advanced_audio_features(audio_path_or_data, sr=None):
    """Extract comprehensive audio features for AI detection"""
    try:
        if isinstance(audio_path_or_data, str):
            y, sr = librosa.load(audio_path_or_data, sr=22050)
        else:
            y = audio_path_or_data
            sr = sr or 22050
        
        duration = librosa.get_duration(y=y, sr=sr)
        
        features = {
            'duration': float(duration),
            'sample_rate': int(sr),
            'rms_energy': float(np.mean(librosa.feature.rms(y=y))),
            'zero_crossing_rate': float(np.mean(librosa.feature.zero_crossing_rate(y))),
        }
        
        # Spectral features
        centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
        
        features['spectral_centroid_mean'] = float(np.mean(centroid))
        features['spectral_centroid_std'] = float(np.std(centroid))
        features['spectral_rolloff_mean'] = float(np.mean(rolloff))
        features['spectral_bandwidth_mean'] = float(np.mean(bandwidth))
        
        # MFCC
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        features['mfcc_mean'] = float(np.mean(mfcc))
        features['mfcc_std'] = float(np.std(mfcc))
        features['mfcc_range'] = float(np.ptp(mfcc))
        
        # Chroma
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        features['chroma_mean'] = float(np.mean(chroma))
        features['chroma_std'] = float(np.std(chroma))
        
        # Tempogram (rhythmic content)
        onset_strength = librosa.onset.onset_strength(y=y, sr=sr)
        features['onset_strength_mean'] = float(np.mean(onset_strength))
        features['onset_strength_max'] = float(np.max(onset_strength))
        
        # Spectral contrast
        contrast = librosa.feature.spectral_contrast(y=y, sr=sr)
        features['spectral_contrast_mean'] = float(np.mean(contrast))
        
        # Autocorrelation (periodicity)
        fft_result = np.abs(fft(y[:min(len(y), sr*5)]))  # First 5 seconds
        features['fft_magnitude_mean'] = float(np.mean(fft_result))
        
        return features
    
    except Exception as e:
        print(f"Feature extraction error: {e}")
        return {}


def analyze_image_from_array(img):
    """Analyze image from numpy array (for live camera)"""
    try:
        if img is None:
            return 'UNKNOWN', 50, ['Image data is invalid'], {}, 'image'
        
        h, w = img.shape[:2]
        if h < 50 or w < 50:
            return 'AI GENERATED', 75, ['Frame dimensions suspiciously small'], {}, 'image'
        
        reasons = []
        confidence_score = 50
        details = {}
        
        # Check 1: Image Noise Analysis
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        noise_var = np.var(gray)
        details['noise_variance'] = float(noise_var)
        
        if noise_var > 100:
            reasons.append('✓ Natural image noise detected')
            confidence_score += 15
        elif noise_var > 50:
            reasons.append('✓ Normal noise distribution found')
            confidence_score += 10
        else:
            reasons.append('⚠ Suspiciously smooth - possible AI generation')
            confidence_score -= 20
        
        # Check 2: Color Consistency
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        h_channel = hsv[:, :, 0]
        h_std = np.std(h_channel)
        details['color_std'] = float(h_std)
        
        if 30 < h_std < 100:
            reasons.append('✓ Natural color variation detected')
            confidence_score += 15
        else:
            reasons.append('⚠ Color variation appears artificial')
            confidence_score -= 10
        
        # Check 3: Edge Distribution
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.count_nonzero(edges) / (h * w)
        details['edge_density'] = float(edge_density)
        
        if 0.02 < edge_density < 0.2:
            reasons.append('✓ Natural edge distribution found')
            confidence_score += 15
        else:
            reasons.append('⚠ Edge distribution suggests artificial content')
            confidence_score -= 15
        
        # Check 4: Lighting Consistency
        brightness = hsv[:, :, 2]
        brightness_var = np.var(brightness)
        details['brightness_variance'] = float(brightness_var)
        
        if 500 < brightness_var < 3000:
            reasons.append('✓ Consistent natural lighting patterns')
            confidence_score += 15
        else:
            reasons.append('⚠ Unusual lighting inconsistencies detected')
            confidence_score -= 10
        
        # Check 5: Compression Artifacts
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        blur_score = np.var(laplacian)
        details['laplacian_variance'] = float(blur_score)
        
        if blur_score > 100:
            reasons.append('✓ Sharp natural image characteristics')
            confidence_score += 10
        else:
            reasons.append('⚠ Possible compression or blurring artifacts')
            confidence_score -= 10
        
        # Final decision
        if confidence_score > 70:
            result = 'REAL'
            final_confidence = min(95, confidence_score)
        elif confidence_score > 45:
            result = 'REAL'
            final_confidence = min(80, confidence_score)
        elif confidence_score > 20:
            result = 'AI GENERATED'
            final_confidence = abs(100 - confidence_score)
        else:
            result = 'AI GENERATED'
            final_confidence = min(90, abs(100 - confidence_score))
        
        return result, final_confidence, reasons, details, 'image'
    
    except Exception as e:
        return 'UNKNOWN', 50, [f'Analysis error: {str(e)}'], {}, 'image'


def analyze_video(filepath):
    """Analyze video frame by frame"""
    try:
        cap = cv2.VideoCapture(filepath)
        
        if not cap.isOpened():
            return 'UNKNOWN', 50, ['Unable to open video file'], [], {}, 'video'
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        
        if total_frames == 0:
            return 'UNKNOWN', 50, ['Video has no frames'], [], {}, 'video'
        
        # Analyze every Nth frame (to reduce processing)
        frame_interval = max(1, fps // 2)  # Analyze 2 frames per second
        frame_results = []
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Only analyze every Nth frame
            if frame_count % frame_interval == 0:
                result, confidence, reasons, details, _ = analyze_image_from_array(frame)
                timestamp = frame_count / fps if fps > 0 else 0
                
                frame_results.append({
                    'frame_number': frame_count,
                    'timestamp': f"{int(timestamp // 60):02d}:{int(timestamp % 60):02d}",
                    'result': result,
                    'confidence': int(confidence),
                    'reasons': reasons
                })
            
            frame_count += 1
        
        cap.release()
        
        if not frame_results:
            return 'UNKNOWN', 50, ['Could not extract frames from video'], [], {}, 'video'
        
        # Calculate overall statistics
        real_count = sum(1 for f in frame_results if f['result'] == 'REAL')
        ai_count = sum(1 for f in frame_results if f['result'] == 'AI GENERATED')
        unknown_count = sum(1 for f in frame_results if f['result'] == 'UNKNOWN')
        
        real_percentage = (real_count / len(frame_results) * 100) if frame_results else 0
        ai_percentage = (ai_count / len(frame_results) * 100) if frame_results else 0
        
        # Overall verdict
        if real_percentage > 70:
            overall_result = 'REAL'
            overall_confidence = min(95, int(real_percentage))
        elif ai_percentage > 70:
            overall_result = 'AI GENERATED'
            overall_confidence = min(95, int(ai_percentage))
        else:
            overall_result = 'MIXED'
            overall_confidence = 50
        
        reasons = [
            f'✓ Analyzed {len(frame_results)} frames',
            f'✓ Real frames: {real_count} ({real_percentage:.1f}%)',
            f'⚠ AI frames: {ai_count} ({ai_percentage:.1f}%)',
            f'? Unknown: {unknown_count}'
        ]
        
        details = {
            'real_frames': int(real_count),
            'ai_frames': int(ai_count),
            'unknown_frames': int(unknown_count),
            'real_percentage': float(real_percentage),
            'ai_percentage': float(ai_percentage),
            'total_frames_analyzed': len(frame_results),
            'video_fps': int(fps)
        }
        
        return overall_result, overall_confidence, reasons, frame_results, details, 'video'
    
    except Exception as e:
        return 'UNKNOWN', 50, [f'Video analysis error: {str(e)}'], [], {}, 'video'


def analyze_image(filepath):
    """Analyze static image file"""
    try:
        img = cv2.imread(filepath)
        if img is None:
            return 'UNKNOWN', 50, ['Could not read image file'], {}, 'image'
        
        result, confidence, reasons, details, file_type = analyze_image_from_array(img)
        return result, confidence, reasons, details, file_type
    
    except Exception as e:
        return 'UNKNOWN', 50, [f'Image analysis error: {str(e)}'], {}, 'image'

def analyze_file(filepath):
    """Main file analysis dispatcher"""
    try:
        ext = os.path.splitext(filepath)[1].lower()
        
        if ext in ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp']:
            result, confidence, reasons, details, file_type = analyze_image(filepath)
            return result, confidence, reasons, [], details, file_type
        elif ext in ['.mp4', '.avi', '.mov', '.flv', '.mkv', '.webm']:
            result, confidence, reasons, frame_results, details, file_type = analyze_video(filepath)
            return result, confidence, reasons, frame_results, details, file_type
        elif ext in ['.mp3', '.wav', '.flac', '.aac', '.m4a']:
            result, confidence, reasons, details, file_type = analyze_audio_deep(filepath)
            return result, confidence, reasons, [], details, file_type
        else:
            return 'UNKNOWN', 50, [f'Unsupported file format: {ext}'], [], {}, 'unknown'
    
    except Exception as e:
        return 'UNKNOWN', 50, [f'File analysis error: {str(e)}'], [], {}, 'unknown'


@app.route('/')
def home():
    """Home page"""
    try:
        init_db()  # Ensure database is initialized
        return render_template('index.html')
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/upload')
def upload():
    """Upload page (requires authentication)"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    try:
        return render_template('upload.html')
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/analyze', methods=['POST'])
def analyze():
    """Analyze uploaded file or URL with advanced speaker detection"""
    try:
        filepath = None
        filename = None
        audio_from_video = False
        
        # Check for file upload or URL input
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            filename = secure_filename(file.filename)
            
            if not filename:
                return jsonify({'error': 'Invalid filename'}), 400
            
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            
            try:
                file.save(filepath)
            except Exception as e:
                return jsonify({'error': f'Failed to save file: {str(e)}'}), 500
        
        elif 'url' in request.form and request.form['url'].strip():
            url = request.form['url'].strip()
            
            filepath, error_msg = download_file_from_url(url)
            if filepath is None:
                return jsonify({'error': f'Failed to download file: {error_msg}'}), 400
            
            filename = os.path.basename(filepath)
        
        else:
            return jsonify({'error': 'No file or URL provided'}), 400
        
        # Analyze the file
        try:
            result, confidence, reasons, frame_results, details, file_type = analyze_file(filepath)
        except Exception as e:
            return jsonify({'error': f'Analysis failed: {str(e)}'}), 500
        
        # Extract metadata
        metadata_str = extract_metadata(filepath)
        
        # Initialize spectrograms list
        spectrograms = []
        spectrogram_freq = None
        
        # Handle audio files and video audio extraction
        audio_to_analyze = None
        if file_type == 'audio':
            audio_to_analyze = filepath
        elif file_type == 'video':
            # Extract audio from video for speaker analysis
            extracted_audio = extract_audio_from_video(filepath)
            if extracted_audio and os.path.exists(extracted_audio):
                audio_to_analyze = extracted_audio
                audio_from_video = True
                reasons.insert(0, '🎵 Audio extracted from video for voice analysis')
        
        # Perform advanced speaker analysis if audio available
        speaker_spectrograms = {}
        if audio_to_analyze and os.path.exists(audio_to_analyze):
            try:
                # Perform speaker diarization
                diarization = perform_speaker_diarization(audio_to_analyze)
                num_speakers = diarization.get('num_speakers', 1)
                details['speaker_diarization'] = diarization
                
                # Generate advanced multi-view spectrogram
                main_spectrogram = generate_advanced_mel_spectrogram(audio_to_analyze, 22050)
                if main_spectrogram:
                    spectrograms.append({
                        'speaker_id': 'main',
                        'data': main_spectrogram,
                        'label': 'Main Audio Analysis' if file_type == 'audio' else 'Video Audio Analysis'
                    })
                
                # Separate and analyze individual speakers
                if num_speakers > 1:
                    separated = separate_voices_by_speaker(audio_to_analyze, num_speakers)
                    if separated:
                        for i, speaker_info in enumerate(separated):
                            speaker_id = speaker_info['speaker_id']
                            speaker_audio = speaker_info['audio']
                            sr = speaker_info['sr']
                            
                            # Generate speaker-specific spectrogram
                            speaker_spec = generate_advanced_mel_spectrogram(speaker_audio, sr, speaker_id=speaker_id)
                            if speaker_spec:
                                spectrograms.append({
                                    'speaker_id': speaker_id,
                                    'data': speaker_spec,
                                    'label': f'Speaker {speaker_id} Analysis'
                                })
                            
                            # Extract speaker-specific features
                            speaker_features = extract_advanced_audio_features(speaker_audio, sr)
                            details[f'speaker_{speaker_id}_analysis'] = speaker_features
            
            except Exception as e:
                print(f"Speaker analysis error: {e}")
        
        # Save to database
        analysis_details_str = str(details)
        save_to_database(
            filename=filename,
            file_type=file_type,
            prediction=result,
            confidence_score=confidence,
            analysis_details=analysis_details_str,
            spectrogram_freq=spectrogram_freq,
            metadata_info=metadata_str
        )
        
        # Store results in session
        session['analysis'] = {
            'result': result,
            'confidence': int(confidence),
            'reasons': reasons if reasons else ['Analysis completed'],
            'filename': filename,
            'file_type': file_type,
            'frame_results': frame_results,
            'details': details,
            'metadata': metadata_str,
            'spectrograms': spectrograms,
            'audio_extracted_from_video': audio_from_video
        }
        
        # Clean up uploaded files
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
            # Clean up extracted audio
            if audio_from_video and audio_to_analyze:
                for uploaded_file in os.listdir(app.config['UPLOAD_FOLDER']):
                    try:
                        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], uploaded_file))
                    except:
                        pass
        except:
            pass
        
        # respond with analysis summary so client can show result
        return jsonify({
            'success': True,
            'result': result,
            'confidence': int(confidence),
            'reasons': reasons
        })
    
    except Exception as e:
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500

@app.route('/live-camera')
def live_camera():
    """Live camera detection page"""
    try:
        return render_template('live_camera.html')
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/analyze-frame', methods=['POST'])
def analyze_frame():
    """Analyze live camera frame"""
    try:
        # Validate file presence
        if 'frame' not in request.files:
            return jsonify({'error': 'No frame data'}), 400
        
        file = request.files['frame']
        
        if file.filename == '':
            return jsonify({'error': 'No frame data'}), 400
        
        # Read image directly from uploaded file
        file_bytes = np.frombuffer(file.read(), np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        
        if img is None:
            return jsonify({'error': 'Invalid image data'}), 400
        
        # Analyze the frame
        result, confidence, reasons, _, _ = analyze_image_from_array(img)
        
        return jsonify({
            'result': result,
            'confidence': int(confidence),
            'reasons': reasons
        })
    
    except Exception as e:
        return jsonify({'error': f'Frame analysis failed: {str(e)}'}), 500

@app.route('/result')
def result():
    """Result page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    try:
        analysis = session.get('analysis')
        if not analysis:
            return redirect(url_for('upload'))
        return render_template('result.html', analysis=analysis)
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/database')
def database():
    """Database history page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    try:
        init_db()
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute('SELECT * FROM content_analysis ORDER BY timestamp DESC LIMIT 100')
        results = c.fetchall()
        conn.close()
        
        # Convert to list of dicts
        data = [dict(row) for row in results]
        
        return render_template('database.html', analyses=data)
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.errorhandler(404)
def not_found(e):
    return redirect(url_for('home'))

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='127.0.0.1', port=5000)