import pytest
from unittest.mock import MagicMock, patch
from services.analysis import AnalysisService

@pytest.fixture
def mock_seo_crew():
    with patch('services.analysis.SeoCrew') as MockSeoCrew:
        mock_instance = MockSeoCrew.return_value
        mock_crew = MagicMock()
        mock_instance.crew.return_value = mock_crew
        yield mock_instance, mock_crew

def test_parse_seo_output_structured(mock_seo_crew):
    service = AnalysisService()
    
    raw_output = """
    Here is the optimized copy:
    
    1. TÍTULO: This is a Viral Title
    
    2. DESCRIÇÃO: This is a great description with keywords.
    It spans multiple lines.
    
    3. HASHTAGS: #viral #video #test
    """
    
    result = service._parse_seo_output(raw_output)
    
    assert result['title'] == "This is a Viral Title"
    assert result['description'] == "This is a great description with keywords.\n    It spans multiple lines."
    assert result['hashtags'] == "#viral #video #test"

def test_parse_seo_output_fallback(mock_seo_crew):
    service = AnalysisService()
    
    # Test fallback if regex fails but markers exist
    raw_output = "1. TÍTULO: Simple Title 2. DESCRIÇÃO: Simple Desc 3. HASHTAGS: #simple"
    
    result = service._parse_seo_output(raw_output)
    
    assert result['title'] == "Simple Title"
    assert result['description'] == "Simple Desc"
    assert result['hashtags'] == "#simple"

def test_generate_metadata_success(mock_seo_crew):
    mock_instance, mock_crew = mock_seo_crew
    service = AnalysisService()
    
    # Mock the kickoff return value
    mock_crew.kickoff.return_value = "1. TÍTULO: Test Title 2. DESCRIÇÃO: Test Desc 3. HASHTAGS: #test"
    
    metadata = service.generate_metadata("transcript text", "job-123")
    
    assert metadata['title'] == "Test Title"
    assert metadata['description'] == "Test Desc"
    assert metadata['hashtags'] == "#test"
    
    mock_crew.kickoff.assert_called_once_with(inputs={'clip_transcript': "transcript text"})

def test_generate_metadata_failure(mock_seo_crew):
    mock_instance, mock_crew = mock_seo_crew
    service = AnalysisService()
    
    # Mock exception
    mock_crew.kickoff.side_effect = Exception("Crew failed")
    
    metadata = service.generate_metadata("transcript text", "job-123")
    
    assert metadata == {}
