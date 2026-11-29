export default class API {
    getUserOrganizationInfo() {
        return Promise.resolve({ body: { name: 'ACME' } });
    }
}
