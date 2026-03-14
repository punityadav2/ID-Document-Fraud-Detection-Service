"""
Report Generation Module
Compiles analysis results and generates fraud detection reports
"""
import logging
import json
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


class RiskScorer:
    """Calculates fraud risk scores based on analysis data"""
    
    # Signal weights (importance in fraud detection)
    SIGNAL_WEIGHTS = {
        # Critical (40% weight)
        'ela_high_error': 40,
        'copy_move_detected': 40,
        'rectangular_cuts': 35,
        
        # Moderate (30% weight)
        'histogram_inconsistent': 30,
        'text_height_inconsistent': 28,
        'blur_detected': 25,
        
        # Minor (20% weight)
        'edge_density_high': 15,
        'compression_low_quality': 12,
        'ocr_low_confidence': 10,
    }
    
    @staticmethod
    def calculate_risk_score(analysis_results: dict) -> tuple:
        """
        Calculate overall fraud risk score (0-100)
        
        Args:
            analysis_results: Complete analysis results
            
        Returns:
            tuple: (risk_score, risk_level, risk_breakdown)
        """
        signals = []
        
        # Extract signals from analysis
        tampering = analysis_results.get('tampering', {})
        quality = analysis_results.get('quality', {})
        text = analysis_results.get('text', {})
        
        # ELA Analysis (tampering detection)
        ela_data = tampering.get('ela', {})
        if ela_data.get('error_percentage', 0) > 10:
            signals.append({
                'signal': 'ela_high_error',
                'weight': RiskScorer.SIGNAL_WEIGHTS['ela_high_error'],
                'reason': f"High error level: {ela_data.get('error_percentage', 0):.1f}%",
                'severity': 'high',
                'category': 'tampering'
            })
        elif ela_data.get('error_percentage', 0) > 3:
            signals.append({
                'signal': 'ela_medium_error',
                'weight': int(RiskScorer.SIGNAL_WEIGHTS['ela_high_error'] * 0.5),
                'reason': f"Medium error level: {ela_data.get('error_percentage', 0):.1f}%",
                'severity': 'medium',
                'category': 'tampering'
            })

        # Copy-move forgery
        copy_move = tampering.get('copy_move', {})
        if copy_move.get('forgery_likelihood') in ['medium', 'high']:
            signals.append({
                'signal': 'copy_move_detected',
                'weight': RiskScorer.SIGNAL_WEIGHTS['copy_move_detected'],
                'reason': f"Copy-move forgery likelihood: {copy_move.get('forgery_likelihood')}",
                'severity': 'high',
                'category': 'tampering'
            })
        elif copy_move.get('forgery_likelihood') == 'low':
            signals.append({
                'signal': 'copy_move_possible',
                'weight': int(RiskScorer.SIGNAL_WEIGHTS['copy_move_detected'] * 0.4),
                'reason': f"Possible copy-move forgery: low likelihood",
                'severity': 'medium',
                'category': 'tampering'
            })

        # Rectangular cuts
        edges = tampering.get('edges', {})
        if edges.get('rectangular_regions', 0) > 2:
            signals.append({
                'signal': 'rectangular_cuts',
                'weight': RiskScorer.SIGNAL_WEIGHTS['rectangular_cuts'],
                'reason': f"Found {edges.get('rectangular_regions', 0)} rectangular regions (cut/paste pattern)",
                'severity': 'high',
                'category': 'tampering'
            })
        elif edges.get('rectangular_regions', 0) > 0:
            signals.append({
                'signal': 'rectangular_cuts_possible',
                'weight': int(RiskScorer.SIGNAL_WEIGHTS['rectangular_cuts'] * 0.5),
                'reason': f"Possible cut/paste pattern: {edges.get('rectangular_regions', 0)} regions",
                'severity': 'medium',
                'category': 'tampering'
            })

        # Histogram inconsistency
        histogram = tampering.get('histogram', {})
        if histogram.get('splicing_suspicion') in ['medium', 'high']:
            signals.append({
                'signal': 'histogram_inconsistent',
                'weight': RiskScorer.SIGNAL_WEIGHTS['histogram_inconsistent'],
                'reason': f"Color histogram inconsistency: {histogram.get('splicing_suspicion')}",
                'severity': 'medium',
                'category': 'image_quality'
            })
        
        # Text analysis
        text_data = text.get('text_consistency', {})
        if text_data.get('text_alignment_suspicion') in ['medium', 'high']:
            signals.append({
                'signal': 'text_height_inconsistent',
                'weight': RiskScorer.SIGNAL_WEIGHTS['text_height_inconsistent'],
                'reason': f"Text height inconsistency: {text_data.get('text_alignment_suspicion')}",
                'severity': 'medium',
                'category': 'text_fraud'
            })
        
        # Blur detection
        blur = quality.get('blur', {})
        if blur.get('blur_level') in ['blurry', 'very_blurry']:
            signals.append({
                'signal': 'blur_detected',
                'weight': RiskScorer.SIGNAL_WEIGHTS['blur_detected'],
                'reason': f"Image blur detected: {blur.get('blur_level')} (variance: {blur.get('laplacian_variance', 0)})",
                'severity': 'high' if blur.get('blur_level') == 'very_blurry' else 'medium',
                'category': 'image_quality'
            })
        elif blur.get('blur_level') == 'moderate':
            signals.append({
                'signal': 'blur_moderate',
                'weight': int(RiskScorer.SIGNAL_WEIGHTS['blur_detected'] * 0.5),
                'reason': f"Moderate blur detected (variance: {blur.get('laplacian_variance', 0)})",
                'severity': 'medium',
                'category': 'image_quality'
            })
        
        # OCR confidence
        ocr = text.get('text_extraction', {})
        if ocr.get('average_confidence', 100) < 60:
            signals.append({
                'signal': 'ocr_low_confidence',
                'weight': RiskScorer.SIGNAL_WEIGHTS['ocr_low_confidence'],
                'reason': f"Low OCR confidence: {ocr.get('average_confidence', 0):.1f}%",
                'severity': 'low',
                'category': 'text'
            })
        
        # Calculate risk score
        if not signals:
            risk_score = 5  # Minimum baseline score
            risk_level = 'low'
        else:
            # Weighted average
            total_weight = sum(s['weight'] for s in signals)
            max_possible_weight = sum(RiskScorer.SIGNAL_WEIGHTS.values())
            
            # Normalize to 0-100
            risk_score = (total_weight / max_possible_weight) * 100
            risk_score = min(100, max(0, risk_score))  # Clamp to 0-100
            
            # Determine risk level
            if risk_score >= 70:
                risk_level = 'high'
            elif risk_score >= 30:
                risk_level = 'medium'
            else:
                risk_level = 'low'
        
        logger.info(f"Risk Score: {risk_score:.1f}% ({risk_level})")
        
        return risk_score, risk_level, signals


class ReportGenerator:
    """Generates structured fraud detection reports"""
    
    @staticmethod
    def generate_report(file_path: str, analysis_results: dict) -> dict:
        """
        Generate comprehensive fraud detection report
        
        Args:
            file_path: Path to analyzed image
            analysis_results: Complete analysis results
            
        Returns:
            dict: Formatted report
        """
        logger.info(f"Generating fraud detection report for: {file_path}")
        
        # Calculate risk score
        risk_score, risk_level, signals = RiskScorer.calculate_risk_score(analysis_results)
        
        # Extract key findings
        findings = ReportGenerator._extract_findings(signals, analysis_results)
        
        # Generate summary
        summary = ReportGenerator._generate_summary(risk_score, risk_level, findings)
        
        # Build report
        report = {
            'metadata': {
                'file': file_path,
                'timestamp': datetime.utcnow().isoformat(),
                'analysis_version': '1.0',
            },
            'risk_assessment': {
                'score': round(risk_score, 1),
                'level': risk_level,
                'interpretation': ReportGenerator._interpret_risk_level(risk_score),
            },
            'findings': findings,
            'summary': summary,
            'detailed_results': {
                'tampering_detection': analysis_results.get('tampering', {}),
                'image_quality': analysis_results.get('quality', {}),
                'text_analysis': analysis_results.get('text', {}),
                'metadata_info': analysis_results.get('metadata', {}),
            }
        }
        
        return report
    
    @staticmethod
    def _extract_findings(signals: list, analysis_results: dict) -> list:
        """
        Extract and format findings from analysis
        
        Args:
            signals: Risk signals
            analysis_results: Complete analysis
            
        Returns:
            list: Formatted findings
        """
        findings = []
        
        # Add signal-based findings
        for signal in signals:
            findings.append({
                'category': signal['category'],
                'signal': signal['signal'],
                'severity': signal['severity'],
                'reasoning': signal['reason'],
            })
        
        # Add additional observations
        tampering = analysis_results.get('tampering', {})
        ela = tampering.get('ela', {})
        
        if ela.get('error_percentage', 0) > 0:
            findings.append({
                'category': 'image_analysis',
                'signal': 'ela_analysis',
                'severity': 'informational',
                'reasoning': f"ELA detected {ela.get('error_percentage', 0):.1f}% high-error regions ({ela.get('suspicious_regions', 0)} clusters)",
            })
        
        return findings
    
    @staticmethod
    def _generate_summary(risk_score: float, risk_level: str, findings: list) -> str:
        """
        Generate text summary of assessment
        
        Args:
            risk_score: Risk score (0-100)
            risk_level: Risk level (low/medium/high)
            findings: Findings list
            
        Returns:
            str: Summary text
        """
        high_severity_count = len([f for f in findings if f['severity'] == 'high'])
        medium_severity_count = len([f for f in findings if f['severity'] == 'medium'])
        
        if risk_level == 'high':
            summary = f"Document shows SIGNIFICANT fraud indicators ({risk_score:.0f}% risk). "
            summary += f"Detected {high_severity_count} critical and {medium_severity_count} moderate concerns. "
            summary += "Document should be rejected and reported for further investigation."
        
        elif risk_level == 'medium':
            summary = f"Document exhibits MODERATE fraud indicators ({risk_score:.0f}% risk). "
            summary += f"Found {medium_severity_count} moderate concerns that warrant careful review. "
            summary += "Additional verification recommended before acceptance."
        
        else:  # low
            summary = f"Document appears GENUINE with LOW fraud risk ({risk_score:.0f}% risk). "
            if findings:
                summary += f"Found {len(findings)} minor observations. "
            summary += "Document quality and authenticity are acceptable."
        
        return summary
    
    @staticmethod
    def _interpret_risk_level(score: float) -> str:
        """
        Provide interpretation of risk score
        
        Args:
            score: Risk score (0-100)
            
        Returns:
            str: Interpretation
        """
        if score >= 75:
            return "Very likely forged or heavily tampered"
        elif score >= 60:
            return "Probably forged or significantly altered"
        elif score >= 45:
            return "Likely has been modified or edited"
        elif score >= 30:
            return "May contain alterations or inconsistencies"
        elif score >= 15:
            return "Mostly appears genuine with minor concerns"
        else:
            return "Appears to be genuine authentic document"
    
    @staticmethod
    def export_json(report: dict, output_path: Optional[str] = None) -> str:
        """
        Export report as JSON
        
        Args:
            report: Report dictionary
            output_path: Optional path to save
            
        Returns:
            str: JSON string
        """
        json_str = json.dumps(report, indent=2)
        
        if output_path:
            try:
                with open(output_path, 'w') as f:
                    f.write(json_str)
                logger.info(f"Report saved to: {output_path}")
            except Exception as e:
                logger.error(f"Error saving report: {str(e)}")
        
        return json_str


def compile_analysis_report(file_path: str, 
                           metadata_results: dict,
                           visual_results: dict,
                           ocr_results: dict,
                           ollama_results: Optional[dict] = None) -> dict:
    """
    Compile all analysis results into a single report
    
    Args:
        file_path: Path to analyzed image
        metadata_results: Metadata extraction results
        visual_results: Visual tampering detection results
        ocr_results: OCR analysis results
        ollama_results: Optional LLM analysis results
        
    Returns:
        dict: Comprehensive report
    """
    # Combine all analysis results
    combined_analysis = {
        'metadata': metadata_results,
        'tampering': visual_results.get('tampering_detection', {}),
        'quality': visual_results.get('sharpness_analysis', {}),
        'text': {
            'text_extraction': ocr_results.get('text_extraction', {}),
            'text_regions': ocr_results.get('text_regions', {}),
            'text_consistency': ocr_results.get('text_consistency', {}),
        }
    }
    
    # Generate report
    report = ReportGenerator.generate_report(file_path, combined_analysis)
    
    # Add LLM analysis if available
    if ollama_results:
        report['llm_analysis'] = ollama_results
    
    return report
