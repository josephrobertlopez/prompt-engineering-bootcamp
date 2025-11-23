"""
Tests for CLI interface and main orchestrator
"""

import pytest
import tempfile
import yaml
from pathlib import Path
import sys
import os

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from main import load_config, get_default_config, parse_arguments


def test_load_config_valid():
    """Test loading valid configuration file."""
    # Create temporary config file
    config_data = {
        'thresholds': {
            'cognitive_load': 7,
            'entropy_bits': 2.5,
            'gini_coefficient': 0.4
        },
        'weights': {
            'heading_h2': 1.0,
            'bullet': 1.0
        }
    }

    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(config_data, f)
        temp_config_path = f.name

    try:
        config = load_config(temp_config_path)
        assert config['thresholds']['cognitive_load'] == 7
        assert config['thresholds']['entropy_bits'] == 2.5
        assert config['weights']['heading_h2'] == 1.0
    finally:
        os.unlink(temp_config_path)


def test_load_config_missing_file():
    """Test error handling for missing config file."""
    with pytest.raises(FileNotFoundError) as exc_info:
        load_config('nonexistent-config.yaml')

    assert 'Configuration file not found' in str(exc_info.value)


def test_load_config_missing_sections():
    """Test error handling for config missing required sections."""
    # Config without 'weights' section
    incomplete_config = {
        'thresholds': {
            'cognitive_load': 7,
            'entropy_bits': 2.5,
            'gini_coefficient': 0.4
        }
    }

    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(incomplete_config, f)
        temp_config_path = f.name

    try:
        with pytest.raises(ValueError) as exc_info:
            load_config(temp_config_path)
        assert 'missing required sections' in str(exc_info.value)
    finally:
        os.unlink(temp_config_path)


def test_load_config_missing_thresholds():
    """Test error handling for missing threshold values."""
    # Config without 'entropy_bits' threshold
    incomplete_thresholds = {
        'thresholds': {
            'cognitive_load': 7,
            'gini_coefficient': 0.4
            # Missing: entropy_bits
        },
        'weights': {
            'heading_h2': 1.0
        }
    }

    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(incomplete_thresholds, f)
        temp_config_path = f.name

    try:
        with pytest.raises(ValueError) as exc_info:
            load_config(temp_config_path)
        assert 'thresholds missing' in str(exc_info.value)
    finally:
        os.unlink(temp_config_path)


def test_load_config_invalid_yaml():
    """Test error handling for invalid YAML syntax."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write('thresholds:\n  cognitive_load: [invalid yaml structure')
        temp_config_path = f.name

    try:
        with pytest.raises(yaml.YAMLError):
            load_config(temp_config_path)
    finally:
        os.unlink(temp_config_path)


def test_get_default_config():
    """Test default configuration structure."""
    config = get_default_config()

    # Verify all required sections exist
    assert 'thresholds' in config
    assert 'weights' in config
    assert 'brand' in config

    # Verify threshold defaults
    assert config['thresholds']['cognitive_load'] == 7
    assert config['thresholds']['entropy_bits'] == 2.5
    assert config['thresholds']['gini_coefficient'] == 0.4

    # Verify weight defaults
    assert config['weights']['heading_h2'] == 1.0
    assert config['weights']['bullet'] == 1.0
    assert config['weights']['mermaid_node'] == 1.0


def test_parse_arguments_valid():
    """Test CLI argument parsing with valid inputs."""
    # Create temporary markdown file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write('# Test Presentation')
        temp_input_path = f.name

    try:
        # Simulate command-line arguments
        test_args = [
            '--input', temp_input_path,
            '--output', '/tmp/test-output.md',
            '--config', 'analyzer-config.yaml'
        ]

        # Mock sys.argv
        original_argv = sys.argv
        sys.argv = ['main.py'] + test_args

        try:
            args = parse_arguments()
            assert args.input == temp_input_path
            assert args.output == '/tmp/test-output.md'
            assert args.config == 'analyzer-config.yaml'
            assert args.verbose is False
        finally:
            sys.argv = original_argv
    finally:
        os.unlink(temp_input_path)


def test_parse_arguments_verbose():
    """Test CLI argument parsing with verbose flag."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write('# Test Presentation')
        temp_input_path = f.name

    try:
        test_args = [
            '--input', temp_input_path,
            '--verbose'
        ]

        original_argv = sys.argv
        sys.argv = ['main.py'] + test_args

        try:
            args = parse_arguments()
            assert args.verbose is True
        finally:
            sys.argv = original_argv
    finally:
        os.unlink(temp_input_path)


def test_parse_arguments_short_flags():
    """Test CLI argument parsing with short flags (-i, -o, -c, -v)."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write('# Test Presentation')
        temp_input_path = f.name

    try:
        test_args = [
            '-i', temp_input_path,
            '-o', '/tmp/output.md',
            '-c', 'custom-config.yaml',
            '-v'
        ]

        original_argv = sys.argv
        sys.argv = ['main.py'] + test_args

        try:
            args = parse_arguments()
            assert args.input == temp_input_path
            assert args.output == '/tmp/output.md'
            assert args.config == 'custom-config.yaml'
            assert args.verbose is True
        finally:
            sys.argv = original_argv
    finally:
        os.unlink(temp_input_path)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
