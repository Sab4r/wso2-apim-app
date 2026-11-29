// Babel config used ONLY by Jest (the WSO2 webapps keep their own webpack/babel build).
module.exports = {
    presets: [
        ['@babel/preset-env', { targets: { node: 'current' } }],
        ['@babel/preset-react', { runtime: 'classic' }],
    ],
};
