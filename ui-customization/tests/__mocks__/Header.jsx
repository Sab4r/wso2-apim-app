import React from 'react';

export default function Header({ user }) {
    return <header data-testid='header'>{user && user.name}</header>;
}
