"""
Recommendation Engine
Generates personalized improvement suggestions based on analysis.
"""

import logging
from typing import Dict, List, Tuple
import numpy as np

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """
    Generates personalized recommendations to improve developer profile.
    """
    
    # Recommendation thresholds
    RECOMMENDATIONS = {
        'follower_ratio': {
            'threshold': 0.3,
            'message': 'Increase your network by gaining more followers. Share your projects and contribute to open-source communities.',
            'priority': 'medium'
        },
        'repository_productivity': {
            'threshold': 0.01,
            'message': 'Create more repositories. Aim for at least one project per month to demonstrate consistent productivity.',
            'priority': 'high'
        },
        'repository_quality': {
            'threshold': 0.3,
            'message': 'Focus on repository quality. Aim to have at least 30% of your repos receive stars or recognition.',
            'priority': 'medium'
        },
        'documentation_habit': {
            'threshold': 0.4,
            'message': 'Improve documentation. Add README files and descriptions to at least 40% of your repositories.',
            'priority': 'medium'
        },
        'star_attraction': {
            'threshold': 0.3,
            'message': 'Create more impactful projects. Aim for repositories that attract stars from the community.',
            'priority': 'high'
        },
        'pull_request_activity': {
            'threshold': 0.2,
            'message': 'Increase collaboration. Submit more pull requests to open-source projects to demonstrate teamwork.',
            'priority': 'high'
        },
        'issue_engagement': {
            'threshold': 0.2,
            'message': 'Engage with issues. Open issues and discuss problems in public repositories to show active participation.',
            'priority': 'medium'
        },
        'activity_recency': {
            'threshold': 0.5,
            'message': 'Stay active on GitHub. Maintain regular contributions - aim for commits/activity within the last week.',
            'priority': 'high'
        },
        'language_diversity': {
            'threshold': 0.3,
            'message': 'Expand your technical skills. Learn and work with additional programming languages.',
            'priority': 'low'
        },
        'profile_completeness': {
            'threshold': 0.7,
            'message': 'Complete your profile. Add bio, location, company, website, and profile picture for better visibility.',
            'priority': 'medium'
        },
        'tech_Python': {
            'threshold': 0.3,
            'message': 'Strengthen Python skills. Python expertise is highly valued in modern development roles.',
            'priority': 'medium'
        },
        'tech_React': {
            'threshold': 0.2,
            'message': 'Explore React. Front-end frameworks like React are increasingly important in full-stack development.',
            'priority': 'low'
        },
        'tech_Docker': {
            'threshold': 0.2,
            'message': 'Learn Docker and containerization. DevOps skills are crucial for deployment and scaling.',
            'priority': 'medium'
        },
    }
    
    def __init__(self, score: float = None):
        """
        Initialize recommendation engine.
        
        Args:
            score: Current prediction score (0-100)
        """
        self.score = score or 0
    
    def generate_recommendations(
        self,
        features: Dict[str, float],
        predictions: Dict,
        limit: int = 5
    ) -> List[Dict]:
        """
        Generate personalized recommendations.
        
        Args:
            features: Dictionary of engineered features
            predictions: Model prediction result
            limit: Maximum number of recommendations
            
        Returns:
            List of recommendation dictionaries
        """
        logger.info("Generating recommendations")
        
        recommendations = []
        
        # Analyze each feature
        for feature_name, feature_value in features.items():
            if feature_name in self.RECOMMENDATIONS:
                rec_config = self.RECOMMENDATIONS[feature_name]
                
                # Check if feature is below threshold
                if feature_value < rec_config['threshold']:
                    recommendations.append({
                        'feature': feature_name,
                        'message': rec_config['message'],
                        'priority': rec_config['priority'],
                        'current_value': float(feature_value),
                        'target_value': float(rec_config['threshold']),
                        'gap': float(rec_config['threshold'] - feature_value),
                    })
        
        # Sort by priority and gap size
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        recommendations.sort(
            key=lambda x: (
                priority_order.get(x['priority'], 3),
                -x['gap']
            )
        )
        
        # Return top N recommendations
        return recommendations[:limit]
    
    def get_actionable_steps(self, recommendations: List[Dict]) -> List[str]:
        """
        Convert recommendations into actionable steps.
        
        Args:
            recommendations: List of recommendation dictionaries
            
        Returns:
            List of actionable step strings
        """
        steps = []
        
        for i, rec in enumerate(recommendations, 1):
            step = f"{i}. {rec['message']}"
            steps.append(step)
        
        return steps
    
    def estimate_score_improvement(
        self,
        recommendations: List[Dict],
        improvement_rate: float = 0.1
    ) -> float:
        """
        Estimate potential score improvement if recommendations are followed.
        
        Args:
            recommendations: List of recommendations
            improvement_rate: Expected improvement per recommendation (0-1)
            
        Returns:
            Estimated new score
        """
        potential_improvement = len(recommendations) * improvement_rate * 10
        new_score = min(100, self.score + potential_improvement)
        
        return new_score
    
    @staticmethod
    def get_technology_recommendations(
        languages: Dict[str, int],
        tech_features: Dict[str, float]
    ) -> List[Dict]:
        """
        Generate technology-specific recommendations.
        
        Args:
            languages: Dictionary of languages with counts
            tech_features: Dictionary of technology features
            
        Returns:
            List of technology recommendations
        """
        tech_recommendations = []
        
        # Key technologies to recommend
        key_techs = {
            'tech_Python': 'Python (Data Science, Backend)',
            'tech_JavaScript': 'JavaScript (Web Development)',
            'tech_TypeScript': 'TypeScript (Scalable Frontend)',
            'tech_React': 'React (Modern UI Development)',
            'tech_Docker': 'Docker (Containerization & DevOps)',
            'tech_Kubernetes': 'Kubernetes (Orchestration)',
            'tech_TensorFlow': 'TensorFlow (Machine Learning)',
            'tech_PyTorch': 'PyTorch (Deep Learning)',
        }
        
        for tech_key, tech_name in key_techs.items():
            if tech_features.get(tech_key, 0) < 0.3:
                tech_recommendations.append({
                    'technology': tech_name,
                    'current_level': float(tech_features.get(tech_key, 0)),
                    'message': f'Develop expertise in {tech_name} to broaden your marketability.',
                    'action': f'Create projects using {tech_name} and contribute to related open-source projects.'
                })
        
        return tech_recommendations
    
    @staticmethod
    def get_growth_path(score: float) -> Dict[str, any]:
        """
        Provide a growth path based on current score.
        
        Args:
            score: Current prediction score (0-100)
            
        Returns:
            Dictionary with growth path information
        """
        if score >= 80:
            path = {
                'level': 'Expert',
                'next_milestone': 'Thought Leader',
                'actions': [
                    'Write technical blog posts',
                    'Speak at conferences',
                    'Mentor junior developers',
                    'Lead open-source projects'
                ]
            }
        elif score >= 60:
            path = {
                'level': 'Proficient',
                'next_milestone': 'Expert',
                'actions': [
                    'Contribute to major open-source projects',
                    'Build projects with 50+ stars',
                    'Share knowledge through documentation',
                    'Collaborate with experienced developers'
                ]
            }
        elif score >= 40:
            path = {
                'level': 'Intermediate',
                'next_milestone': 'Proficient',
                'actions': [
                    'Complete 5+ meaningful projects',
                    'Contribute to established projects',
                    'Join development communities',
                    'Learn advanced concepts in your areas'
                ]
            }
        else:
            path = {
                'level': 'Beginner',
                'next_milestone': 'Intermediate',
                'actions': [
                    'Build 3-5 complete projects',
                    'Contribute to beginner-friendly open-source',
                    'Learn core development fundamentals',
                    'Engage with developer communities'
                ]
            }
        
        return path


class JobRoleRecommender:
    """
    Recommends suitable job roles based on developer profile.
    """
    
    ROLES = {
        'Backend Developer': {
            'key_techs': ['Python', 'Java', 'Go', 'Node', 'CSharp'],
            'key_skills': ['total_commits', 'pull_request_activity', 'repository_productivity'],
            'min_score': 40
        },
        'Frontend Developer': {
            'key_techs': ['JavaScript', 'TypeScript', 'React', 'Vue', 'Angular'],
            'key_skills': ['repository_quality', 'star_attraction', 'documentation_habit'],
            'min_score': 40
        },
        'Full Stack Developer': {
            'key_techs': ['Python', 'JavaScript', 'React', 'Node', 'Docker'],
            'key_skills': ['language_diversity', 'overall_activity', 'repository_productivity'],
            'min_score': 50
        },
        'Data Scientist': {
            'key_techs': ['Python', 'TensorFlow', 'PyTorch', 'Pandas', 'NumPy'],
            'key_skills': ['repository_productivity', 'language_diversity', 'documentation_habit'],
            'min_score': 40
        },
        'DevOps Engineer': {
            'key_techs': ['Docker', 'Kubernetes', 'Go', 'Python', 'JavaScript'],
            'key_skills': ['repository_quality', 'community_impact', 'overall_activity'],
            'min_score': 50
        },
        'ML Engineer': {
            'key_techs': ['Python', 'TensorFlow', 'PyTorch', 'Scikit', 'Pandas'],
            'key_skills': ['total_commits', 'repository_productivity', 'language_diversity'],
            'min_score': 60
        }
    }
    
    @staticmethod
    def recommend_roles(features: Dict, score: float) -> List[Dict]:
        """
        Recommend suitable job roles.
        
        Args:
            features: Dictionary of engineered features
            score: Prediction score (0-100)
            
        Returns:
            List of recommended roles with match scores
        """
        role_scores = []
        
        for role_name, role_config in JobRoleRecommender.ROLES.items():
            if score < role_config['min_score']:
                continue
            
            # Calculate role match score
            skill_score = sum(
                features.get(skill, 0) for skill in role_config['key_skills']
            ) / len(role_config['key_skills'])
            
            # Check for relevant technologies
            tech_score = sum(
                features.get(f'tech_{tech}', 0) for tech in role_config['key_techs']
            ) / len(role_config['key_techs'])
            
            # Combined match score
            match_score = (skill_score * 0.6 + tech_score * 0.4) * 100
            
            role_scores.append({
                'role': role_name,
                'match_score': float(match_score),
                'key_technologies': role_config['key_techs'],
            })
        
        # Sort by match score
        role_scores.sort(key=lambda x: x['match_score'], reverse=True)
        
        return role_scores
