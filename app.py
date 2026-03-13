from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
import yt_dlp
import os
import uuid
from pathlib import Path
import threading
import time
from docx import Document
from PyPDF2 import PdfReader, PdfWriter
from pdf2docx import Converter
from PIL import Image
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

# Directorios para archivos
DOWNLOAD_DIR = Path('downloads')
UPLOAD_DIR = Path('uploads')
DOWNLOAD_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(exist_ok=True)

# Limpiar archivos antiguos cada hora
def cleanup_old_files():
    while True:
        time.sleep(3600)  # 1 hora
        current_time = time.time()
        for directory in [DOWNLOAD_DIR, UPLOAD_DIR]:
            for file in directory.glob('*'):
                if current_time - file.stat().st_mtime > 7200:  # 2 horas
                    try:
                        file.unlink()
                    except Exception as e:
                        print(f"Error al eliminar {file}: {e}")

# Iniciar thread de limpieza
cleanup_thread = threading.Thread(target=cleanup_old_files, daemon=True)
cleanup_thread.start()

@app.route('/')
def index():
    return send_file('index.html')

# ========== RUTAS PARA YOUTUBE ==========

@app.route('/download', methods=['POST'])
@app.route('/convert', methods=['POST'])  # Alias para compatibilidad
def download_video():
    try:
        print("=== INICIANDO CONVERSIÓN ===")
        data = request.get_json()
        if not data:
            print("ERROR: No se recibió JSON")
            return jsonify({'error': 'Datos JSON requeridos'}), 400

        url = data.get('url')
        format_type = data.get('format', 'mp3')
        quality = data.get('quality', 'best')

        print(f"Procesando: URL={url}, formato={format_type}, calidad={quality}")

        if not url:
            print("ERROR: URL requerida")
            return jsonify({'error': 'URL requerida'}), 400

        # Generar nombre único
        unique_id = str(uuid.uuid4())[:8]

        # Configurar opciones avanzadas para bypass de restricciones y VPN
        ydl_opts = {
            'outtmpl': str(DOWNLOAD_DIR / f'{unique_id}.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
            'no_check_certificate': True,
            'geo_bypass': True,
            'geo_bypass_country': 'US',
            'extract_flat': False,
            'ignoreerrors': False,
            'no_color': True,
            'age_limit': 99,
            'sleep_interval': 1,
            'max_sleep_interval': 3,
            'retries': 10,
            'fragment_retries': 10,
            'retry_sleep_functions': {'http': lambda n: 2 ** n, 'fragment': lambda n: 2 ** n},
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-us,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            },
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'web', 'ios'],
                    'player_skip': ['js', 'configs', 'webpage'],
                    'skip': ['dash', 'hls'],
                }
            },
            'concurrent_fragment_downloads': 1,
        }

        # Configurar formato
        if format_type == 'mp3':
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        elif format_type == 'mp4':
            if quality != 'best':
                try:
                    quality_num = int(quality.replace('p', ''))
                    ydl_opts.update({
                        'format': f'best[height<={quality_num}]/best[height<={quality_num-60}]/best'
                    })
                except:
                    ydl_opts.update({'format': 'best[height<=720]'})
            else:
                ydl_opts.update({'format': 'best[height<=720]'})
        else:
            ydl_opts.update({'format': 'best'})

        print("Descargando video...")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

            # Ajustar extensión si fue convertida
            if format_type == 'mp3' and not filename.endswith('.mp3'):
                filename = filename.rsplit('.', 1)[0] + '.mp3'

        print(f"✅ Conversión completada: {filename}")
        return jsonify({
            'success': True,
            'filename': Path(filename).name,
            'title': info.get('title', 'Sin título'),
            'duration': info.get('duration', 0),
            'filesize': Path(filename).stat().st_size if Path(filename).exists() else 0
        })

    except Exception as e:
        print(f"❌ ERROR en conversión: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Error interno: {str(e)}'}), 500
    try:
        data = request.get_json()
        url = data.get('url')
        format_type = data.get('format', 'mp3')
        quality = data.get('quality', 'best')
        
        print(f"Procesando descarga: URL={url}, formato={format_type}, calidad={quality}")
        
        # Parsear calidad para obtener el número
        if quality != 'best':
            try:
                # Manejar tanto "720p" como "720"
                quality_str = quality.replace('p', '')
                quality_num = int(quality_str)
            except ValueError:
                quality_num = 720  # default
        else:
            quality_num = None

        if not url:
            return jsonify({'error': 'URL requerida'}), 400

        # Generar nombre único para el archivo
        unique_id = str(uuid.uuid4())[:8]
        
        # Configurar opciones avanzadas para bypass de restricciones
        ydl_opts = {
            'outtmpl': str(DOWNLOAD_DIR / f'{unique_id}.%(ext)s'),
            'quiet': True,  # Volver a quiet para producción
            'no_warnings': True,  # Volver a no warnings
            'no_check_certificate': True,
            'geo_bypass': True,
            'geo_bypass_country': 'US',
            'extract_flat': False,
            'ignoreerrors': False,
            'no_color': True,
            'age_limit': 99,
            'sleep_interval': 1,
            'max_sleep_interval': 5,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-us,en;q=0.5',
                'Sec-Fetch-Mode': 'navigate',
            },
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'web'],
                    'player_skip': ['js', 'configs'],
                }
            }
        }

        if format_type == 'mp3':
            ydl_opts.update({
                'format': 'bestaudio[ext=m4a]/bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'postprocessor_args': {
                    'FFmpegExtractAudio': ['-threads', '1', '-hide_banner', '-loglevel', 'error']
                }
            })
            file_ext = 'mp3'

        elif format_type == 'm4a':
            ydl_opts.update({
                'format': 'bestaudio[ext=m4a]/bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'm4a',
                    'preferredquality': '192',
                }],
                'postprocessor_args': {
                    'FFmpegExtractAudio': ['-threads', '1', '-hide_banner', '-loglevel', 'error']
                }
            })
            file_ext = 'm4a'
        
        elif format_type == 'mp4':
            if quality == 'best':
                format_string = 'best[ext=mp4]/best'
            else:
                format_string = f'bestvideo[ext=mp4][height<={quality_num}]+bestaudio[ext=m4a]/best[ext=mp4][height<={quality_num}]/best[height<={quality_num}]'
            
            ydl_opts.update({
                'format': format_string,
                'merge_output_format': 'mp4',
            })
            file_ext = 'mp4'
        
        elif format_type == 'webm':
            if quality == 'best':
                format_string = 'best[ext=webm]/best'
            else:
                format_string = f'bestvideo[ext=webm][height<={quality_num}]+bestaudio[ext=webm]/best[ext=webm][height<={quality_num}]/best[height<={quality_num}]'
            
            ydl_opts.update({
                'format': format_string,
                'merge_output_format': 'webm',
            })
            file_ext = 'webm'

        # Descargar y convertir el video
        print(f"Iniciando descarga con opciones: format={ydl_opts.get('format', 'N/A')}")
        print(f"Postprocesadores: {ydl_opts.get('postprocessors', 'Ninguno')}")
        try:
            print("Creando instancia de YoutubeDL...")
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                print("Extrayendo información del video...")
                info = ydl.extract_info(url, download=True)
                video_title = info.get('title', 'video')

                print(f"Video descargado exitosamente: {video_title}")
                print(f"Duración: {info.get('duration', 'N/A')} segundos")
                print(f"Canal: {info.get('uploader', 'N/A')}")
                
                # Limpiar el título para usar como nombre de archivo
                safe_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_')).strip()
                safe_title = safe_title[:50]
        except yt_dlp.utils.DownloadError as e:
            error_msg = str(e)
            print(f"Error de descarga: {error_msg}")
            
            # Intentar múltiples estrategias alternativas para videos restringidos
            if "Please sign in" in error_msg or "Sign in to confirm" in error_msg or "HTTP Error 400" in error_msg:
                print("Intentando estrategias alternativas...")
                
                # Estrategia 1: Cliente móvil con diferentes opciones
                try:
                    alt_opts_1 = ydl_opts.copy()
                    alt_opts_1.update({
                        'extractor_args': {
                            'youtube': {
                                'player_client': ['android_music', 'android', 'web_music', 'web'],
                                'player_skip': ['js', 'configs', 'webpage'],
                                'innertube_host': 'm.youtube.com',
                                'innertube_key': 'AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8',
                            }
                        },
                        'http_headers': {
                            'User-Agent': 'Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
                            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                            'Accept-Language': 'en-US,en;q=0.9',
                            'Sec-Fetch-Mode': 'navigate',
                            'Sec-Fetch-Site': 'none',
                            'Sec-Fetch-User': '?1',
                            'Upgrade-Insecure-Requests': '1',
                        },
                        'geo_bypass_country': 'US',
                        'sleep_interval': 1,
                        'max_sleep_interval': 5,
                    })
                    
                    with yt_dlp.YoutubeDL(alt_opts_1) as ydl_alt:
                        info = ydl_alt.extract_info(url, download=True)
                        video_title = info.get('title', 'video')
                        safe_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_')).strip()
                        safe_title = safe_title[:50]
                        print(f"Descarga alternativa 1 exitosa: {video_title}")
                        
                except Exception as alt_e1:
                    print(f"Estrategia 1 falló: {alt_e1}")
                    
                    # Estrategia 2: Cliente web con opciones diferentes
                    try:
                        alt_opts_2 = ydl_opts.copy()
                        alt_opts_2.update({
                            'extractor_args': {
                                'youtube': {
                                    'player_client': ['web_safari', 'web', 'android'],
                                    'player_skip': ['js'],
                                    'innertube_host': 'www.youtube.com',
                                    'innertube_key': 'AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8',
                                }
                            },
                            'http_headers': {
                                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
                                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                                'Accept-Language': 'en-US,en;q=0.9',
                                'Sec-Fetch-Mode': 'navigate',
                            },
                            'geo_bypass_country': 'US',
                            'sleep_interval': 2,
                        })
                        
                        with yt_dlp.YoutubeDL(alt_opts_2) as ydl_alt2:
                            info = ydl_alt2.extract_info(url, download=True)
                            video_title = info.get('title', 'video')
                            safe_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_')).strip()
                            safe_title = safe_title[:50]
                            print(f"Descarga alternativa 2 exitosa: {video_title}")
                            
                    except Exception as alt_e2:
                        print(f"Estrategia 2 también falló: {alt_e2}")
                        
                        # Estrategia 3: Configuración mínima con bypass agresivo
                        try:
                            alt_opts_3 = ydl_opts.copy()
                            alt_opts_3.update({
                                'extractor_args': {
                                    'youtube': {
                                        'player_client': ['tvhtml5v2', 'android', 'web'],
                                        'player_skip': ['js', 'configs', 'webpage'],
                                        'innertube_host': 'www.youtube.com',
                                        'innertube_key': 'AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8',
                                    }
                                },
                                'http_headers': {
                                    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                                    'Accept-Language': 'en-US,en;q=0.9',
                                },
                                'geo_bypass_country': 'US',
                                'sleep_interval': 3,
                                'force_generic_extractor': False,
                            })
                            
                            with yt_dlp.YoutubeDL(alt_opts_3) as ydl_alt3:
                                info = ydl_alt3.extract_info(url, download=True)
                                video_title = info.get('title', 'video')
                                safe_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_')).strip()
                                safe_title = safe_title[:50]
                                print(f"Descarga alternativa 3 exitosa: {video_title}")
                                
                        except Exception as alt_e3:
                            print(f"Todas las estrategias alternativas fallaron: {alt_e3}")
                            return jsonify({'error': 'Este video requiere autenticación o está restringido. YouTube ha implementado medidas de seguridad que impiden la descarga automática. Intenta con un video público diferente o usa la aplicación oficial de YouTube.'}), 400
            
            # Manejar otros errores específicos
            elif "Video unavailable" in error_msg:
                return jsonify({'error': 'El video no está disponible o ha sido eliminado.'}), 400
            elif "Private video" in error_msg:
                return jsonify({'error': 'Este es un video privado. Solo el propietario puede descargarlo.'}), 400
            elif "Age-restricted" in error_msg or "age-restricted" in error_msg:
                return jsonify({'error': 'Este video tiene restricción de edad. No se puede descargar.'}), 400
            elif "Region blocked" in error_msg or "blocked" in error_msg:
                return jsonify({'error': 'Este video está bloqueado en tu región.'}), 400
            elif "copyright" in error_msg.lower():
                return jsonify({'error': 'Este video tiene restricciones de copyright.'}), 400
            else:
                return jsonify({'error': f'Error al descargar el video: {error_msg[:100]}...'}), 500
        except Exception as e:
            error_msg = str(e)
            print(f"Error general: {error_msg}")
            return jsonify({'error': f'Error inesperado: {error_msg}'}), 500

        # Encontrar el archivo descargado
        downloaded_files = list(DOWNLOAD_DIR.glob(f'{unique_id}*'))
        print(f"Archivos encontrados con patrón {unique_id}*: {downloaded_files}")
        if not downloaded_files:
            return jsonify({'error': 'No se encontró el archivo descargado'}), 500
        
        downloaded_file = downloaded_files[0]  # Tomar el primer archivo encontrado
        print(f"Archivo seleccionado: {downloaded_file}")
        
        if not downloaded_file.exists():
            return jsonify({'error': 'Error al procesar el archivo'}), 500

        # Construir respuesta
        actual_ext = downloaded_file.suffix[1:]  # Obtener la extensión real del archivo
        filename = f"{safe_title}.{actual_ext}"
        download_url = f"/download-file/{downloaded_file.name}"

        return jsonify({
            'success': True,
            'downloadUrl': download_url,
            'filename': filename
        })

    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': f'Error al procesar el video: {str(e)}'}), 500

@app.route('/info', methods=['POST'])
def get_video_info():
    try:
        data = request.get_json()
        url = data.get('url')

        if not url:
            return jsonify({'error': 'URL requerida'}), 400

        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'no_check_certificate': True,
            'geo_bypass': True,
            'geo_bypass_country': 'US',
            'extract_flat': False,
            'age_limit': 99,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-us,en;q=0.5',
                'Sec-Fetch-Mode': 'navigate',
            }
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                return jsonify({
                    'title': info.get('title'),
                    'duration': info.get('duration'),
                    'thumbnail': info.get('thumbnail'),
                    'channel': info.get('uploader'),
                    'view_count': info.get('view_count'),
                    'upload_date': info.get('upload_date'),
                    'is_private': info.get('availability') == 'private',
                    'age_restricted': info.get('age_limit') is not None
                })
        except yt_dlp.utils.DownloadError as e:
            error_msg = str(e)
            print(f"Error al obtener info del video: {error_msg}")
            
            # Intentar con configuración alternativa para videos restringidos
            if "Please sign in" in error_msg or "Sign in to confirm" in error_msg or "HTTP Error 400" in error_msg:
                try:
                    alt_opts = ydl_opts.copy()
                    alt_opts.update({
                        'extractor_args': {
                            'youtube': {
                                'player_client': ['android_music', 'android', 'web'],
                                'player_skip': ['js', 'configs', 'webpage'],
                                'innertube_host': 'm.youtube.com',
                            }
                        },
                        'http_headers': {
                            'User-Agent': 'Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
                        },
                    })
                    
                    with yt_dlp.YoutubeDL(alt_opts) as ydl_alt:
                        info = ydl_alt.extract_info(url, download=False)
                        
                        return jsonify({
                            'title': info.get('title'),
                            'duration': info.get('duration'),
                            'thumbnail': info.get('thumbnail'),
                            'channel': info.get('uploader'),
                            'view_count': info.get('view_count'),
                            'upload_date': info.get('upload_date'),
                            'is_private': info.get('availability') == 'private',
                            'age_restricted': info.get('age_limit') is not None,
                            'access_note': 'Video accesible con configuración alternativa'
                        })
                        
                except Exception as alt_e:
                    print(f"Configuración alternativa también falló: {alt_e}")
                    return jsonify({
                        'error': 'Este video requiere autenticación. YouTube ha implementado medidas de seguridad que requieren iniciar sesión para acceder a este contenido.',
                        'requires_auth': True
                    }), 400
            
            # Manejar otros errores específicos
            elif "Video unavailable" in error_msg:
                return jsonify({'error': 'El video no está disponible o ha sido eliminado.'}), 400
            elif "Private video" in error_msg:
                return jsonify({'error': 'Este es un video privado. Solo el propietario puede acceder a él.'}), 400
            elif "Age-restricted" in error_msg or "age-restricted" in error_msg:
                return jsonify({'error': 'Este video tiene restricción de edad y requiere verificación.'}), 400
            elif "Region blocked" in error_msg or "blocked" in error_msg:
                return jsonify({'error': 'Este video está bloqueado en tu región.'}), 400
            elif "copyright" in error_msg.lower():
                return jsonify({'error': 'Este video tiene restricciones de copyright.'}), 400
            else:
                return jsonify({'error': f'Error al obtener información del video: {error_msg[:100]}...'}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ========== RUTAS PARA CONVERSIÓN DE DOCUMENTOS ==========

@app.route('/convert-document', methods=['POST'])
def convert_document():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No se recibió ningún archivo'}), 400
        
        file = request.files['file']
        convert_to = request.form.get('convertTo', 'pdf')
        
        if file.filename == '':
            return jsonify({'error': 'Nombre de archivo vacío'}), 400
        
        # Generar ID único
        unique_id = str(uuid.uuid4())[:8]
        
        # Guardar archivo original
        original_ext = Path(file.filename).suffix.lower()
        original_path = UPLOAD_DIR / f"{unique_id}_original{original_ext}"
        file.save(str(original_path))
        
        # Realizar la conversión
        converted_file = None
        
        # WORD a PDF
        if original_ext in ['.doc', '.docx'] and convert_to == 'pdf':
            converted_file = convert_word_to_pdf(original_path, unique_id)
        
        # PDF a WORD
        elif original_ext == '.pdf' and convert_to in ['doc', 'docx']:
            converted_file = convert_pdf_to_word(original_path, unique_id)
        
        # WORD a TXT
        elif original_ext in ['.doc', '.docx'] and convert_to == 'txt':
            converted_file = convert_word_to_txt(original_path, unique_id)
        
        # PDF a TXT
        elif original_ext == '.pdf' and convert_to == 'txt':
            converted_file = convert_pdf_to_txt(original_path, unique_id)
        
        # TXT a PDF
        elif original_ext == '.txt' and convert_to == 'pdf':
            converted_file = convert_txt_to_pdf(original_path, unique_id)
        
        # TXT a WORD
        elif original_ext == '.txt' and convert_to in ['doc', 'docx']:
            converted_file = convert_txt_to_word(original_path, unique_id)
        
        # Imagen a PDF
        elif original_ext in ['.jpg', '.jpeg', '.png', '.bmp'] and convert_to == 'pdf':
            converted_file = convert_image_to_pdf(original_path, unique_id)
        
        else:
            return jsonify({'error': f'Conversión no soportada: {original_ext} a {convert_to}'}), 400
        
        if not converted_file or not converted_file.exists():
            return jsonify({'error': 'Error al convertir el archivo'}), 500
        
        # Obtener nombre base del archivo original
        base_name = Path(file.filename).stem
        safe_name = "".join(c for c in base_name if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_name = safe_name[:50]
        
        download_url = f"/download-file/{converted_file.name}"
        filename = f"{safe_name}.{converted_file.suffix[1:]}"
        
        return jsonify({
            'success': True,
            'downloadUrl': download_url,
            'filename': filename
        })
    
    except Exception as e:
        print(f"Error en conversión: {str(e)}")
        return jsonify({'error': f'Error al convertir el documento: {str(e)}'}), 500

# ========== FUNCIONES DE CONVERSIÓN ==========

def convert_word_to_pdf(input_path, unique_id):
    """Convierte Word a PDF usando python-docx y reportlab"""
    try:
        doc = Document(str(input_path))
        output_path = DOWNLOAD_DIR / f"{unique_id}.pdf"
        
        # Crear PDF
        c = canvas.Canvas(str(output_path), pagesize=letter)
        width, height = letter
        
        y_position = height - 50
        
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text = paragraph.text
                c.drawString(50, y_position, text[:100])
                y_position -= 20
                
                if y_position < 50:
                    c.showPage()
                    y_position = height - 50
        
        c.save()
        return output_path
    except Exception as e:
        print(f"Error convirtiendo Word a PDF: {e}")
        return None

def convert_pdf_to_word(input_path, unique_id):
    """Convierte PDF a Word usando pdf2docx"""
    try:
        output_path = DOWNLOAD_DIR / f"{unique_id}.docx"
        cv = Converter(str(input_path))
        cv.convert(str(output_path))
        cv.close()
        return output_path
    except Exception as e:
        print(f"Error convirtiendo PDF a Word: {e}")
        return None

def convert_word_to_txt(input_path, unique_id):
    """Convierte Word a TXT"""
    try:
        doc = Document(str(input_path))
        output_path = DOWNLOAD_DIR / f"{unique_id}.txt"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for paragraph in doc.paragraphs:
                f.write(paragraph.text + '\n')
        
        return output_path
    except Exception as e:
        print(f"Error convirtiendo Word a TXT: {e}")
        return None

def convert_pdf_to_txt(input_path, unique_id):
    """Convierte PDF a TXT"""
    try:
        output_path = DOWNLOAD_DIR / f"{unique_id}.txt"
        reader = PdfReader(str(input_path))
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for page in reader.pages:
                text = page.extract_text()
                f.write(text + '\n')
        
        return output_path
    except Exception as e:
        print(f"Error convirtiendo PDF a TXT: {e}")
        return None

def convert_txt_to_pdf(input_path, unique_id):
    """Convierte TXT a PDF"""
    try:
        output_path = DOWNLOAD_DIR / f"{unique_id}.pdf"
        
        with open(input_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        c = canvas.Canvas(str(output_path), pagesize=letter)
        width, height = letter
        y_position = height - 50
        
        for line in lines:
            if line.strip():
                c.drawString(50, y_position, line.strip()[:100])
                y_position -= 15
                
                if y_position < 50:
                    c.showPage()
                    y_position = height - 50
        
        c.save()
        return output_path
    except Exception as e:
        print(f"Error convirtiendo TXT a PDF: {e}")
        return None

def convert_txt_to_word(input_path, unique_id):
    """Convierte TXT a Word"""
    try:
        output_path = DOWNLOAD_DIR / f"{unique_id}.docx"
        doc = Document()
        
        with open(input_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    doc.add_paragraph(line.strip())
        
        doc.save(str(output_path))
        return output_path
    except Exception as e:
        print(f"Error convirtiendo TXT a Word: {e}")
        return None

def convert_image_to_pdf(input_path, unique_id):
    """Convierte imagen a PDF"""
    try:
        output_path = DOWNLOAD_DIR / f"{unique_id}.pdf"
        image = Image.open(str(input_path))
        
        if image.mode == 'RGBA':
            image = image.convert('RGB')
        
        image.save(str(output_path), 'PDF', resolution=100.0)
        return output_path
    except Exception as e:
        print(f"Error convirtiendo imagen a PDF: {e}")
        return None

@app.route('/download-file/<filename>')
def download_file(filename):
    try:
        file_path = DOWNLOAD_DIR / filename
        if not file_path.exists():
            return jsonify({'error': 'Archivo no encontrado'}), 404
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Servidor iniciado en http://localhost:5000")
    print("📁 Los archivos se guardarán en:", DOWNLOAD_DIR.absolute())
    app.run(debug=True, host='0.0.0.0', port=5000)
