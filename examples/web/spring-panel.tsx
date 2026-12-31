// Requires React and motion. Presentational state change with reduced motion.
import { useReducedMotion, motion } from 'motion/react';
export function StatusMarker({ active }: { active: boolean }) {
  const reduce = useReducedMotion();
  return (
    <motion.span aria-hidden="true"
      initial={false}
      animate={{ scale: reduce ? 1 : active ? 1.08 : 1, opacity: active ? 1 : 0.5 }}
      transition={reduce ? { duration: 0 } : { type: 'spring', stiffness: 380, damping: 30 }}
      style={{ display: 'inline-block', width: 10, height: 10,
        borderRadius: '50%', background: active ? '#26735b' : '#6b7280' }}
    />
  );
}
