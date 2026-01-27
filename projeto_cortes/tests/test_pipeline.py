import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add src to path so we can import modules
sys.path.append(os.path.join(os.path.dirname(__file__), '../src/viral_cuts'))

# Mock the heavy libraries BEFORE importing main
sys.modules['whisperx'] = MagicMock()
sys.modules['moviepy'] = MagicMock()
sys.modules['moviepy.editor'] = MagicMock()
sys.modules['moviepy.video'] = MagicMock()
sys.modules['moviepy.video.io'] = MagicMock()
sys.modules['moviepy.video.io.VideoFileClip'] = MagicMock()
sys.modules['moviepy.video.fx'] = MagicMock()
sys.modules['moviepy.video.fx.all'] = MagicMock()
sys.modules['mediapipe'] = MagicMock()
sys.modules['cv2'] = MagicMock()

from main import main

class TestViralCutsPipeline(unittest.TestCase):
    @patch('main.Transcriber')
    @patch('main.ViralCutsCrew')
    @patch('main.SmartCropper')
    @patch('glob.glob')
    def test_pipeline_flow(self, mock_glob, mock_cropper, mock_crew, mock_transcriber):
        # Setup mocks
        def glob_side_effect(pathname):
            if pathname.endswith('*.mp4'):
                return ['test_video.mp4']
            return []
        mock_glob.side_effect = glob_side_effect
        
        # Mock Transcriber
        transcriber_instance = mock_transcriber.return_value
        transcriber_instance.transcribe.return_value = [
            {'start': 0, 'end': 10, 'text': 'Hello world', 'speaker': 'SPEAKER_01'}
        ]
        
        # Mock Crew
        crew_instance = mock_crew.return_value
        # Crew output is complex, usually a result object with raw output
        mock_result = MagicMock()
        # Simulate the string output from the agent
        mock_result.__str__.return_value = '''
        ```json
        [
            {
                "start_time": 0,
                "end_time": 5,
                "title": "Test Clip",
                "virality_score": 9,
                "reasoning": "It is funny"
            }
        ]
        ```
        '''
        crew_instance.crew.return_value.kickoff.return_value = mock_result
        
        # Run main
        main()
        
        # Assertions
        transcriber_instance.transcribe.assert_called_once()
        crew_instance.crew.return_value.kickoff.assert_called_once()
        mock_cropper.return_value.process_video.assert_called_once()

if __name__ == '__main__':
    unittest.main()
