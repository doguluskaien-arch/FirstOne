function handler(event) {
    // NOTE: This example function is for a viewer request event trigger. 
    // Choose viewer request for event trigger when you associate this function with a distribution. 
    
    let request = event.request;
    let uri = request.uri;
    let pathsToMe = ["/api/auth/me", "/api/me/avatars"];
    if (pathsToMe.includes(uri) || pathsToMe.includes(uri + "/")) {
        var response = {
            statusCode: 401,
            statusDescription: 'Unauthorized',
            headers: {
                'cloudfront-functions': { value: 'generated-by-CloudFront-Functions' }
            },
            body: '{"detail": "Missing access token"}'
        };
        return response;
    }
    
    let pathsToAuth = ["/api/auth/refresh"];
    if (pathsToAuth.includes(uri) || pathsToAuth.includes(uri + "/")) {
        var authResponse = {
            statusCode: 401,
            statusDescription: 'Unauthorized',
            headers: {
                'cloudfront-functions': { value: 'generated-by-CloudFront-Functions' }
            },
            body: '{"detail": "No refresh token."}'
        };
        return authResponse;
    }
    
    let pathsToLogin = ["/login", "/signup", "/forgotpassword", "/download/World%20of%20Slaves_0908_Official_Setup.zip", "/download/World of Slaves_0908_Official_Setup.zip"];
    if (pathsToLogin.includes(uri) || pathsToLogin.includes(uri + "/")) {
        request.uri = "/index.html";
        return request;
    }
    
    // nft200
    let pathsToNft200 = ["/nft200"];
    if (pathsToNft200.includes(uri) || pathsToNft200.includes(uri + "/")) {
        request.uri = "/nft200.html";
        return request;
    }
    
    // careers
    let pathsToCareer = ["/careers"];
    if (pathsToCareer.includes(uri) || pathsToCareer.includes(uri + "/")) {
        request.uri = "/careers/index.html";
        return request;
    }
    
    // collaboration
    let pathsToCollaboration = ["/collaboration"];
    if (pathsToCollaboration.includes(uri) || pathsToCollaboration.includes(uri + "/")) {
        request.uri = "/collaboration/index.html";
        return request;
    }
    
    // campaignlist
    let pathsToCampaignlist = ["/campaignlist"];
    if (pathsToCampaignlist.includes(uri) || pathsToCampaignlist.includes(uri + "/")) {
        request.uri = "/campaignlist/index.html";
        return request;
    }
    
    return request;
    // var response = {
    //     statusCode: 200,
    //     statusDescription: 'OK',
    //     headers: {
    //         'cloudfront-functions': { value: 'generated-by-CloudFront-Functions' }
    //     }
    // };
    // return response;
}