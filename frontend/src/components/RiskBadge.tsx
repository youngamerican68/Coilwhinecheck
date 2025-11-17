/**
 * Visual indicator for risk level assessment.
 */
import React from 'react';
import { RiskLevel } from '../types';
import styles from './RiskBadge.module.css';

interface RiskBadgeProps {
  riskLevel: RiskLevel;
  className?: string;
}

const RISK_CONFIG: Record<RiskLevel, { label: string; color: string; icon: string }> = {
  likely_harmless: {
    label: 'Likely Harmless',
    color: 'success',
    icon: '✓'
  },
  monitor: {
    label: 'Monitor',
    color: 'warning',
    icon: '⚠'
  },
  seek_support: {
    label: 'Seek Support',
    color: 'danger',
    icon: '!'
  }
};

export function RiskBadge({ riskLevel, className = '' }: RiskBadgeProps) {
  const config = RISK_CONFIG[riskLevel];

  return (
    <div className={`${styles.badge} ${styles[config.color]} ${className}`}>
      <span className={styles.icon}>{config.icon}</span>
      <span className={styles.label}>{config.label}</span>
    </div>
  );
}
