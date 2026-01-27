"""CrewAI Crews for viral clip selection and SEO copy generation.

This module defines two crews:
1. ViralCutsCrew - Analyzes transcripts to find viral-worthy clips
2. SeoCrew - Generates SEO-optimized titles, descriptions, and hashtags

Both crews use YAML configuration for agent/task definitions but handle
agent assignment explicitly to avoid CrewAI's WrappedClass issues.
"""
from crewai import Agent, Crew, Process, Task
import yaml
import os
from pathlib import Path


def _load_yaml(filename: str) -> dict:
    """Load a YAML configuration file from the config directory."""
    base_path = Path(__file__).parent / "config"
    filepath = base_path / filename
    with open(filepath, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


class ViralCutsCrew:
    """Crew for selecting viral clips from video transcripts."""
    
    def __init__(self):
        # Load configurations
        self.agents_config = _load_yaml("agents_viral.yaml")
        self.tasks_config = _load_yaml("tasks_viral.yaml")
    
    def viral_content_expert(self) -> Agent:
        """Create the viral content expert agent."""
        config = self.agents_config['viral_content_expert']
        return Agent(
            role=config['role'],
            goal=config['goal'],
            backstory=config['backstory'],
            verbose=True
        )
    
    def select_viral_clips(self) -> Task:
        """Create the viral clip selection task."""
        config = self.tasks_config['select_viral_clips'].copy()
        # Remove agent key if present (we assign it explicitly)
        config.pop('agent', None)
        return Task(
            description=config['description'],
            expected_output=config['expected_output'],
            agent=self.viral_content_expert(),
            output_file='viral_clips.json'
        )
    
    def crew(self) -> Crew:
        """Creates the ViralCuts crew."""
        agent = self.viral_content_expert()
        task = self.select_viral_clips()
        return Crew(
            agents=[agent],
            tasks=[task],
            process=Process.sequential,
            verbose=True,
        )


class SeoCrew:
    """Crew for generating SEO-optimized copy for clips."""
    
    def __init__(self):
        # Load configurations
        self.agents_config = _load_yaml("agents_seo.yaml")
        self.tasks_config = _load_yaml("tasks_seo.yaml")
    
    def seo_copywriter(self) -> Agent:
        """Create the SEO copywriter agent."""
        config = self.agents_config['seo_copywriter']
        return Agent(
            role=config['role'],
            goal=config['goal'],
            backstory=config['backstory'],
            verbose=True
        )
    
    def generate_seo_copy(self) -> Task:
        """Create the SEO copy generation task."""
        config = self.tasks_config['generate_seo_copy'].copy()
        # Remove agent key if present (we assign it explicitly)
        config.pop('agent', None)
        return Task(
            description=config['description'],
            expected_output=config['expected_output'],
            agent=self.seo_copywriter(),
            output_file='seo_copy.txt'
        )
    
    def crew(self) -> Crew:
        """Creates the SeoCrew crew."""
        agent = self.seo_copywriter()
        task = self.generate_seo_copy()
        return Crew(
            agents=[agent],
            tasks=[task],
            process=Process.sequential,
            verbose=True,
        )
