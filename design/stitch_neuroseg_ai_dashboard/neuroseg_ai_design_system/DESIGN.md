---
name: NeuroSeg AI Design System
colors:
  surface: '#0e1416'
  surface-dim: '#0e1416'
  surface-bright: '#343a3c'
  surface-container-lowest: '#090f11'
  surface-container-low: '#171c1f'
  surface-container: '#1b2023'
  surface-container-high: '#252b2d'
  surface-container-highest: '#303638'
  on-surface: '#dee3e6'
  on-surface-variant: '#bcc9ce'
  inverse-surface: '#dee3e6'
  inverse-on-surface: '#2b3134'
  outline: '#869398'
  outline-variant: '#3d494d'
  surface-tint: '#4cd6fb'
  primary: '#4cd6fb'
  on-primary: '#003642'
  primary-container: '#00b4d8'
  on-primary-container: '#00414f'
  inverse-primary: '#00677d'
  secondary: '#d2bbff'
  on-secondary: '#3f008e'
  secondary-container: '#6001d1'
  on-secondary-container: '#c9aeff'
  tertiary: '#4edea3'
  on-tertiary: '#003824'
  tertiary-container: '#19bc84'
  on-tertiary-container: '#00442d'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#b3ebff'
  primary-fixed-dim: '#4cd6fb'
  on-primary-fixed: '#001f27'
  on-primary-fixed-variant: '#004e5f'
  secondary-fixed: '#eaddff'
  secondary-fixed-dim: '#d2bbff'
  on-secondary-fixed: '#25005a'
  on-secondary-fixed-variant: '#5a00c6'
  tertiary-fixed: '#6ffbbe'
  tertiary-fixed-dim: '#4edea3'
  on-tertiary-fixed: '#002113'
  on-tertiary-fixed-variant: '#005236'
  background: '#0e1416'
  on-background: '#dee3e6'
  surface-variant: '#303638'
typography:
  display-lg:
    fontFamily: Outfit
    fontSize: 48px
    fontWeight: '700'
    lineHeight: '1.1'
    letterSpacing: 0.02em
  headline-lg:
    fontFamily: Outfit
    fontSize: 32px
    fontWeight: '600'
    lineHeight: '1.2'
    letterSpacing: 0.01em
  headline-lg-mobile:
    fontFamily: Outfit
    fontSize: 24px
    fontWeight: '600'
    lineHeight: '1.2'
  title-md:
    fontFamily: Outfit
    fontSize: 18px
    fontWeight: '600'
    lineHeight: '1.4'
    letterSpacing: 0.05em
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.6'
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: '1.6'
  label-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '600'
    lineHeight: '1.2'
    letterSpacing: 0.08em
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  sidebar-width: 280px
  container-gap: 1.5rem
  section-padding: 2rem
  grid-unit: 4px
---

## Brand & Style
The design system embodies "Clinical Intelligence at Scale," merging the precision of high-stakes aerospace interfaces with the refined usability of premium medical SaaS. It is designed to evoke a sense of absolute reliability, futuristic capability, and focused authority.

The visual direction is a hybrid of **Glassmorphism** and **Corporate/Modern** styles, optimized for high-density data visualization and diagnostic confidence. The interface prioritizes a cinematic, dark-room experience that minimizes eye strain for radiologists while highlighting critical AI-detected anomalies through high-contrast glows and vibrant accents.

## Colors
The palette is built on a "Deep Space" foundation to ensure maximum contrast for medical imaging.

- **Background:** A deep, layered Navy (#080C1A). Use radial gradients (top-left to bottom-right) with a slightly lighter navy (#0E152A) to create perceived depth.
- **Primary (Electric Cyan):** Reserved for the "Path of Success," primary actions, and active AI segments.
- **Secondary (Vivid Purple):** Used for advanced telemetry, secondary data overlays, and interactive hover states.
- **Functional Colors:** Coral Red is strictly reserved for high-priority alerts (e.g., tumor detection). Emerald Green signifies validated healthy tissue or "Ready" system states.
- **Neutral/Surface:** Use semi-transparent slate and blue-gray tones for text and non-critical UI elements to maintain a clear visual hierarchy.

## Typography
The system utilizes a dual-font approach to balance personality with readability.

- **Headings (Outfit):** Chosen for its geometric, modern feel. All major section headers and titles use uppercase tracking to mimic mission-control dashboards. High-contrast white (#FFFFFF) is mandatory for these levels.
- **Body & Data (Inter):** A utilitarian typeface for dense information. Body text should use a muted secondary color (Slate-400) to reduce glare against the dark background. 
- **Labels:** Small labels and metadata use Inter with increased letter spacing and semi-bold weight for legibility at small sizes.

## Layout & Spacing
The layout follows a **Fixed Grid** model designed for high-resolution diagnostic monitors.

- **Sidebar:** A fixed 280px left navigation utilizing backdrop-blur (20px) to separate global navigation from the workspace.
- **Main Canvas:** A flexible area with a `gap-6` (24px) grid system. Elements should align to a 4px baseline rhythm.
- **Breakpoints:**
  - **Desktop (1440px+):** 12-column grid, 24px gutters, 32px outer margins.
  - **Tablet (768px - 1439px):** 8-column grid, 16px gutters, 24px outer margins. Sidebar collapses to icons only (80px).
  - **Mobile:** Single column stack. Sidebar transforms into a bottom navigation bar or hamburger menu.

## Elevation & Depth
Depth is created through transparency and "light-emission" rather than traditional shadows.

- **Glassmorphism:** All cards and modals use a 60% opacity fill with a 16px to 24px `backdrop-filter: blur`. 
- **Borders:** Containers feature a 1px solid border. Use a low-opacity white (10%) for standard cards and a low-opacity Cyan (30%) for active or highlighted containers.
- **Glows:** Active elements (like the currently selected MRI slice or a primary button) utilize an outer `box-shadow` with a 20px spread, using the Primary Cyan color at 20% opacity.
- **Z-Axis:** 
  - Level 0: Background Navy.
  - Level 1: Standard Cards (Blurred).
  - Level 2: Modals and Popovers (Blurred + 1px white border).
  - Level 3: Alerts and Critical Overlays (Coral Red border glow).

## Shapes
The shape language is "Soft-Tech." While the atmosphere is technical, overly sharp corners are avoided to maintain a premium SaaS feel. 

- **Standard Elements:** 0.25rem (4px) radius for inputs and small buttons.
- **Cards & Modals:** 0.75rem (12px) radius for a modern, nested appearance.
- **Interactive States:** Use "Hover-Lift" (transform: translateY(-4px)) on all card-based components to provide tactile feedback in a digital space.

## Components
- **Buttons:** Primary buttons are solid Electric Cyan with black text for maximum contrast. Secondary buttons are "Ghost" style with a Cyan border and subtle hover fill.
- **Status Indicators:** Use "Pulsing Dots" for active AI processing. A 4px circle with a 12px outer ring that pulses from 0% to 40% opacity.
- **Cards:** Must include the 1px interior border. Featured cards (e.g., "Critical Findings") use a gradient border transitioning from Primary Cyan to Secondary Purple.
- **Input Fields:** Darker than the surface color (#050811) with a 1px border that glows Cyan on focus. Labels sit strictly above the input in `label-sm` style.
- **Data Series:** Use thin lines (1px - 2px) for charts. Data points should have a "bloom" effect (small radial glow) to emphasize specific coordinates.
- **Navigation:** Sidebar links use a vertical "active indicator" bar (4px wide) in Electric Cyan on the far left of the item when selected.