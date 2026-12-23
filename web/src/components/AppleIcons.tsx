import React from 'react';

interface IconProps {
  className?: string;
  size?: number;
  filled?: boolean;
}

const baseProps = (size: number, className?: string) => ({
  width: size,
  height: size,
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.75,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
  className,
  'aria-hidden': true,
});

export const GraduationCapIcon: React.FC<IconProps> = ({ size = 20, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M2 9.5L12 4.5L22 9.5L12 14.5L2 9.5Z" />
    <path d="M6 11.7V16.5C6 18.2 8.7 19.5 12 19.5C15.3 19.5 18 18.2 18 16.5V11.7" />
    <path d="M21 10V15.5" />
  </svg>
);

export const MagnifyingGlassIcon: React.FC<IconProps> = ({ size = 18, className }) => (
  <svg {...baseProps(size, className)}>
    <circle cx="10.5" cy="10.5" r="6.75" />
    <path d="M15.5 15.5L20.5 20.5" />
  </svg>
);

export const SparklesIcon: React.FC<IconProps> = ({ size = 18, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M12 3L13.6 7.4L18 9L13.6 10.6L12 15L10.4 10.6L6 9L10.4 7.4L12 3Z" />
    <path d="M18.5 14L19.4 16.1L21.5 17L19.4 17.9L18.5 20L17.6 17.9L15.5 17L17.6 16.1L18.5 14Z" />
    <path d="M5.5 14.5L6.2 16.3L8 17L6.2 17.7L5.5 19.5L4.8 17.7L3 17L4.8 16.3L5.5 14.5Z" />
  </svg>
);

export const BookClosedIcon: React.FC<IconProps> = ({ size = 18, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M5 4.5C5 3.67 5.67 3 6.5 3H18.5C19.05 3 19.5 3.45 19.5 4V19.5C19.5 20.05 19.05 20.5 18.5 20.5H6.5C5.67 20.5 5 19.83 5 19V4.5Z" />
    <path d="M5 17.5C5 16.67 5.67 16 6.5 16H19.5" />
    <path d="M9 7H15.5" />
  </svg>
);

export const RectangleStackIcon: React.FC<IconProps> = ({ size = 18, className }) => (
  <svg {...baseProps(size, className)}>
    <rect x="4" y="9" width="16" height="12" rx="2.5" />
    <path d="M6.5 6H17.5" />
    <path d="M8.5 3H15.5" />
  </svg>
);

export const ChartBarIcon: React.FC<IconProps> = ({ size = 18, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M4 19.5H20" />
    <rect x="5.5" y="11" width="3.2" height="5.5" rx="0.8" />
    <rect x="10.4" y="6.5" width="3.2" height="10" rx="0.8" />
    <rect x="15.3" y="4" width="3.2" height="12.5" rx="0.8" />
  </svg>
);

export const DocTextIcon: React.FC<IconProps> = ({ size = 18, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M14 3H7C5.9 3 5 3.9 5 5V19C5 20.1 5.9 21 7 21H17C18.1 21 19 20.1 19 19V8L14 3Z" />
    <path d="M14 3V8H19" />
    <path d="M8.5 12.5H15.5" />
    <path d="M8.5 16H13.5" />
  </svg>
);

export const StarIcon: React.FC<IconProps> = ({ size = 17, className, filled }) => (
  <svg
    {...baseProps(size, className)}
    fill={filled ? 'currentColor' : 'none'}
  >
    <path d="M12 3.2L14.65 8.58L20.58 9.44L16.29 13.62L17.3 19.53L12 16.74L6.7 19.53L7.71 13.62L3.42 9.44L9.35 8.58L12 3.2Z" />
  </svg>
);

export const CheckmarkCircleIcon: React.FC<IconProps> = ({ size = 18, className, filled }) => (
  <svg {...baseProps(size, className)}>
    <circle
      cx="12"
      cy="12"
      r="9"
      fill={filled ? 'currentColor' : 'none'}
    />
    <path
      d="M8.5 12.3L10.8 14.6L15.6 9.5"
      stroke={filled ? '#FFFFFF' : 'currentColor'}
      strokeWidth={filled ? 2 : 1.75}
    />
  </svg>
);

export const FlameIcon: React.FC<IconProps> = ({ size = 17, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M12.5 2.8C12.8 6.2 10 7.6 10 10.2C10 11.4 10.9 12.2 12 12.2C13.5 12.2 14.4 10.9 14.3 9.2C16.8 10.8 18.2 13.2 18.2 15.6C18.2 18.8 15.5 21.2 12 21.2C8.5 21.2 5.8 18.8 5.8 15.2C5.8 11.8 8.3 8.1 12.5 2.8Z" />
  </svg>
);

export const SpeakerWaveIcon: React.FC<IconProps> = ({ size = 17, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M4.5 9.5H8L12.5 5.5V18.5L8 14.5H4.5C3.95 14.5 3.5 14.05 3.5 13.5V10.5C3.5 9.95 3.95 9.5 4.5 9.5Z" />
    <path d="M16 9C17.1 10.1 17.7 11.5 17.7 12C17.7 12.5 17.1 13.9 16 15" />
    <path d="M18.8 6.5C20.4 8.2 21.2 10.1 21.2 12C21.2 13.9 20.4 15.8 18.8 17.5" />
  </svg>
);

export const SunMaxIcon: React.FC<IconProps> = ({ size = 18, className }) => (
  <svg {...baseProps(size, className)}>
    <circle cx="12" cy="12" r="4" />
    <path d="M12 2.5V4.5M12 19.5V21.5M4.5 12H2.5M21.5 12H19.5M5.3 5.3L6.7 6.7M17.3 17.3L18.7 18.7M18.7 5.3L17.3 6.7M6.7 17.3L5.3 18.7" />
  </svg>
);

export const MoonIcon: React.FC<IconProps> = ({ size = 18, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M20.2 14.6A8.5 8.5 0 0 1 9.4 3.8A8.5 8.5 0 1 0 20.2 14.6Z" />
  </svg>
);

export const ChevronRightIcon: React.FC<IconProps> = ({ size = 16, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M9 6L15 12L9 18" />
  </svg>
);

export const ChevronLeftIcon: React.FC<IconProps> = ({ size = 16, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M15 6L9 12L15 18" />
  </svg>
);

export const XmarkCircleIcon: React.FC<IconProps> = ({ size = 16, className }) => (
  <svg {...baseProps(size, className)}>
    <circle cx="12" cy="12" r="9" />
    <path d="M9.5 9.5L14.5 14.5M14.5 9.5L9.5 14.5" />
  </svg>
);

export const ArrowClockwiseIcon: React.FC<IconProps> = ({ size = 17, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M20 12A8 8 0 1 1 17.6 6.3" />
    <path d="M20 4V8.5H15.5" />
  </svg>
);

export const SquareAndArrowUpIcon: React.FC<IconProps> = ({ size = 17, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M12 14.5V3.5" />
    <path d="M8.5 7L12 3.5L15.5 7" />
    <path d="M5 12.5V19C5 20.1 5.9 21 7 21H17C18.1 21 19 20.1 19 19V12.5" />
  </svg>
);

export const ArrowUpRightIcon: React.FC<IconProps> = ({ size = 15, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M7 17L17 7" />
    <path d="M8.5 7H17V15.5" />
  </svg>
);

export const ClockIcon: React.FC<IconProps> = ({ size = 16, className }) => (
  <svg {...baseProps(size, className)}>
    <circle cx="12" cy="12" r="9" />
    <path d="M12 7.5V12.2L15.2 14" />
  </svg>
);

export const QuoteBubbleIcon: React.FC<IconProps> = ({ size = 17, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M4 6.5C4 5.12 5.12 4 6.5 4H17.5C18.88 4 20 5.12 20 6.5V14.5C20 15.88 18.88 17 17.5 17H9.5L5 20.5V17H6.5C5.12 17 4 15.88 4 14.5V6.5Z" />
    <path d="M8.5 9.5H15.5" />
    <path d="M8.5 12.5H13" />
  </svg>
);

export const ChecklistIcon: React.FC<IconProps> = ({ size = 17, className }) => (
  <svg {...baseProps(size, className)}>
    <path d="M9 6.5H20" />
    <path d="M9 12H20" />
    <path d="M9 17.5H20" />
    <path d="M4 6.5L5.2 7.7L7 5.5" />
    <path d="M4 12L5.2 13.2L7 11" />
    <path d="M4 17.5L5.2 18.7L7 16.5" />
  </svg>
);
