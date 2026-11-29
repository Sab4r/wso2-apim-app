import React from 'react';

// Real component sanitises HTML; the mock only exposes what it received.
export default function HTMLRender({ html }) {
    return <div data-testid='html-render'>{html}</div>;
}
