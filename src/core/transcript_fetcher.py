import re
from youtube_transcript_api import YouTubeTranscriptApi
from PySide6.QtCore import QObject, Signal

class TranscriptFetcher(QObject):
    finished = Signal(str)
    error = Signal(str)

    def __init__(self):
        super().__init__()

    @staticmethod
    def extract_video_id(url):
        """
        Extracts the video ID from various YouTube URL formats.
        """
        if not url:
            return None
            
        patterns = [
            r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
            r'(?:be\/)([0-9A-Za-z_-]{11}).*',
            r'(?:embed\/)([0-9A-Za-z_-]{11}).*',
            r'(?:shorts\/)([0-9A-Za-z_-]{11}).*'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        # If it's already an 11-char ID
        if len(url) == 11 and re.match(r'^[0-9A-Za-z_-]{11}$', url):
            return url
            
        return None

    def fetch(self, video_id_or_url):
        """
        Fetches the transcript and returns it as a single string.
        """
        try:
            video_id = self.extract_video_id(video_id_or_url)
            if not video_id:
                self.error.emit("Invalid YouTube URL or Video ID")
                return

            # Note: The installed version (1.2.4) uses instance methods
            api = YouTubeTranscriptApi()
            
            # Use fetch which is a shortcut for list().find_transcript().fetch()
            # We try common languages or let it pick default
            try:
                transcript_obj = api.fetch(video_id, languages=['en', 'hi', 'en-US'])
            except Exception:
                # Fallback to listing and finding what's available if fetch fails with specific languages
                transcript_list = api.list(video_id)
                transcript_obj = transcript_list.find_transcript(['en', 'hi', 'en-GB', 'en-US'])
                transcript_obj = transcript_obj.fetch()

            # The fetch() call returns a FetchedTranscript object which is iterable
            # Each element is a FetchedTranscriptSnippet (dataclass with text, start, duration)
            full_text = " ".join([snippet.text for snippet in transcript_obj])
            
            # Log success or handle as needed
            self.finished.emit(full_text)
            return full_text

        except Exception as e:
            error_msg = str(e)
            if "NoTranscriptFound" in error_msg:
                error_msg = "Transcription is disabled for this video."
            elif "TranscriptsDisabled" in error_msg:
                error_msg = "Transcripts are disabled for this video."
            elif "VideoUnavailable" in error_msg:
                error_msg = "This video is unavailable."
            
            self.error.emit(f"Transcription Error: {error_msg}")
            return None
