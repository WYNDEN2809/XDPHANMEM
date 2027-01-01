// Two elevations projected around the same corner, with a scan over one bay.
export default function Facade() {
  return (
    <svg
      aria-hidden="true"
      className="facade"
      viewBox="0 0 720 840"
      preserveAspectRatio="xMidYMin slice"
    >
      <defs>
        <pattern id="grid" width="42" height="42" patternUnits="userSpaceOnUse">
          <path d="M42 0H0V42" fill="none" stroke="#93dafa" strokeOpacity=".21" />
        </pattern>
        <pattern id="bay" width="56" height="68" patternUnits="userSpaceOnUse">
          <rect width="56" height="68" fill="#1952b3" />
          <path
            d="M1 0V68M53 0V68M0 2H56M0 54H56M0 59H56M28 2V54"
            stroke="#bce5ff"
            strokeWidth="1"
          />
          <path d="M3 5H50V51H3Z" fill="#5099df" opacity=".46" />
          <path d="M3 38L33 5H50L8 51H3Z" fill="#b3e6ff" opacity=".14" />
        </pattern>
        <linearGradient id="shade" x2="0" y2="1">
          <stop stopColor="#052c80" stopOpacity="0" />
          <stop offset="1" stopColor="#042473" stopOpacity=".82" />
        </linearGradient>
      </defs>
      <rect width="720" height="840" fill="url(#grid)" />
      <g fill="none" stroke="#a7e2ff" opacity=".6" strokeDasharray="5 6">
        <path d="M425 55V840M0 440L720 152M0 85L720 330M0 285H720M140 225V840" />
      </g>
      <g transform="matrix(1 -.4 0 1 -23 464)">
        <rect width="448" height="748" fill="url(#bay)" />
        <path
          d="M0 0V-22H448V0ZM0 137H448V148H0ZM0 340H448V352H0Z"
          fill="#428ade"
          stroke="#bce5ff"
        />
      </g>
      <g transform="matrix(1 .34 0 1 425 284.8)">
        <rect width="336" height="680" fill="url(#bay)" />
        <path
          d="M0 0V-22H336V0ZM0 137H336V148H0ZM0 340H336V352H0Z"
          fill="#428ade"
          stroke="#bce5ff"
        />
        <rect y="-22" width="336" height="680" fill="#031e65" opacity=".55" />
      </g>
      <path d="M425 263V840" stroke="#daf2ff" strokeWidth="3" />
      <rect y="480" width="720" height="360" fill="url(#shade)" />
      <g transform="translate(207 435)">
        <rect width="176" height="162" fill="#50e6fe" fillOpacity=".17" stroke="#8ffaff" />
        <path
          d="M0 26V0H26 M150 0H176V26 M176 136V162H150 M26 162H0V136"
          fill="none"
          stroke="#fff"
          strokeWidth="4"
        />
        <path d="M-12 77H188M176 0L267 -82H351" fill="none" stroke="#8ffaff" strokeWidth="2" />
        <circle cx="351" cy="-82" r="5" fill="#baffff" />
        <text x="283" y="-94" fill="white" fontFamily="monospace" fontSize="14">
          W-N01
        </text>
      </g>
    </svg>
  );
}
